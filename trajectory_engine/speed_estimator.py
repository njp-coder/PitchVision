"""Speed estimation from pixel displacement and homography scale.

Formula:
    speed_kmh = (pixel_distance × mpp) / (Δframes / fps) × 3.6

where mpp = metres per pixel derived from the homography at the ball's location.
"""

import math

from trajectory_engine.homography import HomographyEstimator
from trajectory_engine.schemas import BounceEvent, SpeedEstimate, TrajectoryPoint


def _segment_speed(
    pts: list[TrajectoryPoint],
    fps: float,
    homography: HomographyEstimator,
) -> float:
    """Average speed (km/h) over a list of trajectory points."""
    if len(pts) < 2:
        return 0.0

    total_world_dist = 0.0
    for i in range(1, len(pts)):
        dx = pts[i].world_x - pts[i - 1].world_x
        dy = pts[i].world_y - pts[i - 1].world_y
        total_world_dist += math.sqrt(dx * dx + dy * dy)

    delta_frames = pts[-1].frame_id - pts[0].frame_id
    if delta_frames == 0:
        return 0.0

    time_s = delta_frames / fps
    return (total_world_dist / time_s) * 3.6


def estimate_speed(
    points: list[TrajectoryPoint],
    bounce: BounceEvent | None,
    fps: float,
    homography: HomographyEstimator,
) -> SpeedEstimate | None:
    if len(points) < 4:
        return None

    if bounce is None:
        # No bounce — estimate from first third of trajectory
        pre = points[: max(2, len(points) // 3)]
        release_speed = _segment_speed(pre, fps, homography)
        return SpeedEstimate(
            release_speed_kmh=round(release_speed, 1),
            post_bounce_speed_kmh=0.0,
            speed_reduction_pct=0.0,
        )

    pre = [p for p in points if p.frame_id <= bounce.frame_id]
    post = [p for p in points if p.frame_id > bounce.frame_id]

    release_speed = _segment_speed(pre, fps, homography) if len(pre) >= 2 else 0.0
    post_speed = _segment_speed(post, fps, homography) if len(post) >= 2 else 0.0

    reduction = 0.0
    if release_speed > 0:
        reduction = round(((release_speed - post_speed) / release_speed) * 100, 1)

    return SpeedEstimate(
        release_speed_kmh=round(release_speed, 1),
        post_bounce_speed_kmh=round(post_speed, 1),
        speed_reduction_pct=reduction,
    )
