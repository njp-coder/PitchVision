#!/usr/bin/env python3
"""PitchVision CLI — cricket ball tracking and analytics.

Usage:
    python run.py --video clip.mp4
    python run.py --video clip.mp4 --output ./out/ --fps 30
    python run.py --video clip.mp4 --serve           # also start API + dashboard
    python run.py --video clip.mp4 --model models/weights/yolov8n_cricket_ball.pt
"""

import argparse
import json
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="pitchvision", description="Cricket ball tracking & analytics")
    p.add_argument("--video", required=True, help="Path to input video file")
    p.add_argument("--output", default="output", help="Output directory (default: output/)")
    p.add_argument("--fps", type=float, default=None, help="Override source FPS")
    p.add_argument(
        "--model",
        default="models/weights/yolov8n.pt",
        help="YOLOv8 weights path",
    )
    p.add_argument("--serve", action="store_true", help="Start API server + dashboard after processing")
    p.add_argument("--no-annotate", action="store_true", help="Skip writing annotated video (faster)")
    return p.parse_args()


def run_pipeline(args: argparse.Namespace) -> None:
    video_path = Path(args.video)
    if not video_path.exists():
        print(f"[ERROR] Video not found: {video_path}")
        sys.exit(1)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"  PitchVision — {video_path.name}")
    print(f"{'='*50}\n")

    # ── 1. Ingestion ──────────────────────────────────────
    from video_ingestion.config import IngestionConfig
    from video_ingestion.ingestor import VideoIngestor
    from video_ingestion.sources.file_source import FileVideoSource

    source = FileVideoSource(video_path)
    meta = source.get_metadata()
    fps = args.fps or meta.fps

    print(f"[1/5] Loading video   {meta.width}×{meta.height} @ {meta.fps:.1f}fps  ({meta.total_frames} frames)")

    ingestor = VideoIngestor(IngestionConfig(target_fps=fps))
    packets = list(ingestor.ingest(source))
    print(f"      → {len(packets)} frames extracted")

    # ── 2. Detection & Tracking ───────────────────────────
    from ball_detection.config import DetectionConfig
    from ball_detection.pipeline import DetectionPipeline

    print(f"[2/5] Detecting balls  (model: {args.model})")
    det_config = DetectionConfig(model_path=args.model)
    pipeline = DetectionPipeline(det_config)

    from trajectory_engine.config import TrajectoryConfig
    from trajectory_engine.trajectory import TrajectoryBuilder

    traj_builder = TrajectoryBuilder(TrajectoryConfig(fps=fps))
    all_frames = []
    trajectories = []
    total = len(packets)

    for i, packet in enumerate(packets):
        all_frames.append(packet.frame)
        dets = list(pipeline.process(iter([packet])))
        for det in dets:
            completed = traj_builder.add_detection(det)
            trajectories.extend(completed)

        # Progress indicator
        if i % max(1, total // 10) == 0:
            pct = int((i + 1) / total * 100)
            print(f"      {pct:3d}% [{i+1}/{total}]", end="\r")

    trajectories.extend(traj_builder.flush())
    print(f"\n      → {len(trajectories)} deliveries tracked")

    # ── 3. Analytics ──────────────────────────────────────
    from analytics_engine.pitch_map import PitchMapAnalyzer

    print("[3/5] Computing analytics")
    analyzer = PitchMapAnalyzer()
    analytics = analyzer.analyze(trajectories)

    # ── 4. Write outputs ──────────────────────────────────
    stem = video_path.stem

    if not args.no_annotate:
        print("[4/5] Writing annotated video")
        from trajectory_engine.visualizer import TrajectoryVisualizer

        annotated_path = str(out_dir / f"annotated_{stem}.mp4")
        TrajectoryVisualizer().write_annotated_video(all_frames, trajectories, annotated_path, fps=fps)
        print(f"      → {annotated_path}")
    else:
        print("[4/5] Skipped (--no-annotate)")

    print("[5/5] Writing reports")

    pitch_map_path = out_dir / f"pitch_map_{stem}.png"
    if analytics.pitch_map.heatmap_png_b64:
        import base64
        pitch_map_path.write_bytes(base64.b64decode(analytics.pitch_map.heatmap_png_b64))
        print(f"      → {pitch_map_path}")

    report_path = out_dir / f"session_report_{stem}.json"
    from analytics_engine.session_stats import delivery_summary

    report = {
        "video": str(video_path),
        "fps": fps,
        "total_deliveries": analytics.total_deliveries,
        "speed_stats": analytics.speed_stats.model_dump(),
        "zone_distribution": analytics.zone_distribution.model_dump(),
        "deliveries": [delivery_summary(t) for t in trajectories],
    }
    report_path.write_text(json.dumps(report, indent=2))
    print(f"      → {report_path}")

    # ── Summary ───────────────────────────────────────────
    print(f"\n{'='*50}")
    print(f"  Done! {analytics.total_deliveries} deliveries analysed")
    sp = analytics.speed_stats
    if sp.avg_kmh > 0:
        print(f"  Speed: avg {sp.avg_kmh} km/h  |  max {sp.max_kmh} km/h")
    zd = analytics.zone_distribution
    print(f"  Zones: GL={zd.good_length}  Full={zd.full}  Yorker={zd.yorker}  Short={zd.short}")
    print(f"{'='*50}\n")


def start_server() -> None:
    import subprocess, threading, webbrowser, time

    print("[serve] Starting API server on http://localhost:8000")
    api_proc = subprocess.Popen(
        ["uvicorn", "api_gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
    )
    time.sleep(2)
    webbrowser.open("http://localhost:3000")
    try:
        api_proc.wait()
    except KeyboardInterrupt:
        api_proc.terminate()


def main() -> None:
    args = parse_args()
    run_pipeline(args)
    if args.serve:
        start_server()


if __name__ == "__main__":
    main()
