"""TrajectoryBuilder accumulates BallDetection objects per track_id and emits
TrajectoryResult when a delivery ends (gap in detections or explicit flush).
"""

from collections import defaultdict

from ball_detection.schemas import BallDetection
from trajectory_engine.bounce_detector import find_bounce
from trajectory_engine.config import TrajectoryConfig
from trajectory_engine.homography import HomographyEstimator
from trajectory_engine.schemas import TrajectoryPoint, TrajectoryResult
from trajectory_engine.smoother import smooth_trajectory
from trajectory_engine.speed_estimator import estimate_speed


class TrajectoryBuilder:
    def __init__(
        self,
        config: TrajectoryConfig | None = None,
        homography: HomographyEstimator | None = None,
    ) -> None:
        self.config = config or TrajectoryConfig()
        self.homography = homography or HomographyEstimator()
        self._tracks: dict[int, list[BallDetection]] = defaultdict(list)
        self._last_frame: dict[int, int] = {}

    def add_detection(self, det: BallDetection) -> list[TrajectoryResult]:
        """Add a detection; returns any completed TrajectoryResults."""
        completed: list[TrajectoryResult] = []

        # Check for gap that signals a delivery ended for this track
        last = self._last_frame.get(det.track_id)
        if last is not None and (det.frame_id - last) > self.config.max_gap_frames:
            result = self._finalize(det.track_id)
            if result:
                completed.append(result)
            self._tracks[det.track_id] = []

        self._tracks[det.track_id].append(det)
        self._last_frame[det.track_id] = det.frame_id
        return completed

    def flush(self) -> list[TrajectoryResult]:
        """Finalize all open tracks (call at end of video)."""
        results = []
        for track_id in list(self._tracks.keys()):
            result = self._finalize(track_id)
            if result:
                results.append(result)
        self._tracks.clear()
        self._last_frame.clear()
        return results

    def _finalize(self, track_id: int) -> TrajectoryResult | None:
        dets = self._tracks.get(track_id, [])
        if len(dets) < self.config.min_points:
            return None

        # Build raw trajectory points with world coords
        raw_points = []
        for d in dets:
            wx, wy = self.homography.pixel_to_world(d.center_x, d.center_y)
            raw_points.append(
                TrajectoryPoint(
                    frame_id=d.frame_id,
                    timestamp_ms=d.timestamp_ms,
                    pixel_x=d.center_x,
                    pixel_y=d.center_y,
                    world_x=wx,
                    world_y=wy,
                )
            )

        # Smooth pixel coordinates
        px_smooth = smooth_trajectory(
            [p.pixel_x for p in raw_points],
            window=self.config.savgol_window,
            poly=self.config.savgol_poly,
        )
        py_smooth = smooth_trajectory(
            [p.pixel_y for p in raw_points],
            window=self.config.savgol_window,
            poly=self.config.savgol_poly,
        )

        smoothed_points = []
        for i, pt in enumerate(raw_points):
            wx, wy = self.homography.pixel_to_world(px_smooth[i], py_smooth[i])
            smoothed_points.append(
                TrajectoryPoint(
                    frame_id=pt.frame_id,
                    timestamp_ms=pt.timestamp_ms,
                    pixel_x=px_smooth[i],
                    pixel_y=py_smooth[i],
                    world_x=wx,
                    world_y=wy,
                )
            )

        bounce = find_bounce(smoothed_points)
        speed = estimate_speed(smoothed_points, bounce, self.config.fps, self.homography)
        release_pixel = (smoothed_points[0].pixel_x, smoothed_points[0].pixel_y)

        return TrajectoryResult(
            track_id=track_id,
            points=smoothed_points,
            bounce=bounce,
            speed=speed,
            release_pixel=release_pixel,
            frame_start=smoothed_points[0].frame_id,
            frame_end=smoothed_points[-1].frame_id,
        )
