"""Celery task: runs the full PitchVision pipeline for a submitted job."""

import json
from pathlib import Path

import redis

from analytics_engine.pitch_map import PitchMapAnalyzer
from analytics_engine.session_stats import delivery_summary
from api_gateway.config import settings
from api_gateway.workers.celery_app import celery_app
from ball_detection.config import DetectionConfig
from ball_detection.pipeline import DetectionPipeline
from trajectory_engine.config import TrajectoryConfig
from trajectory_engine.trajectory import TrajectoryBuilder
from trajectory_engine.visualizer import TrajectoryVisualizer
from video_ingestion.config import IngestionConfig
from video_ingestion.ingestor import VideoIngestor
from video_ingestion.sources.file_source import FileVideoSource


def _redis_client() -> redis.Redis:
    return redis.from_url(settings.redis_url)


def _set_progress(r: redis.Redis, job_id: str, pct: float, status: str = "processing") -> None:
    r.hset(f"job:{job_id}", mapping={"status": status, "progress_pct": pct})


@celery_app.task(bind=True, name="analysis_worker.run_analysis")
def run_analysis(self, job_id: str, video_path: str, fps_override: float | None = None) -> dict:
    r = _redis_client()
    _set_progress(r, job_id, 0.0)

    try:
        source = FileVideoSource(video_path)
        meta = source.get_metadata()
        fps = fps_override or meta.fps

        ingestor = VideoIngestor(IngestionConfig(target_fps=fps))
        det_config = DetectionConfig(model_path=settings.model_weights_path)
        pipeline = DetectionPipeline(det_config)
        traj_builder = TrajectoryBuilder(TrajectoryConfig(fps=fps))

        all_frames: list = []
        all_detections = []
        trajectories = []

        packets = list(ingestor.ingest(source))
        total = len(packets)

        for i, packet in enumerate(packets):
            all_frames.append(packet.frame)
            dets = list(pipeline.process(iter([packet])))
            for det in dets:
                all_detections.append(det)
                completed = traj_builder.add_detection(det)
                for traj in completed:
                    trajectories.append(traj)
                    r.publish(
                        f"job:{job_id}:stream",
                        json.dumps({"type": "delivery_complete", "delivery": traj.model_dump()}),
                    )

            # Publish frame progress event
            if dets:
                r.publish(
                    f"job:{job_id}:stream",
                    json.dumps({
                        "type": "frame",
                        "frame_id": packet.frame_id,
                        "detections": [d.model_dump() for d in dets],
                    }),
                )

            _set_progress(r, job_id, round((i + 1) / total * 80, 1))

        # Flush remaining open tracks and emit delivery events
        for traj in traj_builder.flush():
            trajectories.append(traj)
            r.publish(
                f"job:{job_id}:stream",
                json.dumps({"type": "delivery_complete", "delivery": traj.model_dump()}),
            )

        _set_progress(r, job_id, 85.0)

        # Analytics
        analyzer = PitchMapAnalyzer()
        analytics = analyzer.analyze(trajectories)

        _set_progress(r, job_id, 90.0)

        # Write annotated video
        out_dir = Path(settings.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = Path(video_path).stem
        annotated_path = str(out_dir / f"annotated_{stem}.mp4")

        visualizer = TrajectoryVisualizer()
        visualizer.write_annotated_video(all_frames, trajectories, annotated_path, fps=fps)

        _set_progress(r, job_id, 95.0)

        # Store results in Redis
        result = {
            "trajectories": [t.model_dump() for t in trajectories],
            "analytics": analytics.model_dump(),
            "deliveries": [delivery_summary(t) for t in trajectories],
            "annotated_video": annotated_path,
        }
        r.hset(f"job:{job_id}", mapping={
            "status": "complete",
            "progress_pct": 100.0,
            "result": json.dumps(result),
        })

        # Publish completion event
        r.publish(
            f"job:{job_id}:stream",
            json.dumps({"type": "job_complete", "summary": analytics.model_dump()}),
        )

        return result

    except Exception as exc:
        r.hset(f"job:{job_id}", mapping={"status": "failed", "error": str(exc)})
        raise
