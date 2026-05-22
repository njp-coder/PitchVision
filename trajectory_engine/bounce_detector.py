"""Detect the bounce point as the local minimum in the ball's pixel-y trajectory.

In image coordinates, y increases downward. The ball falls toward the pitch
(y increases), bounces (local maximum y = closest to ground), then rises
(y decreases). We find the frame with the maximum pixel_y value.
"""

from trajectory_engine.schemas import BounceEvent, TrajectoryPoint


def find_bounce(points: list[TrajectoryPoint]) -> BounceEvent | None:
    """Return the bounce event from a smoothed trajectory, or None if not found."""
    if len(points) < 5:
        return None

    # Look for the frame with maximum pixel_y (lowest in frame = nearest ground)
    # Only search the middle 80% of the trajectory to avoid end artifacts
    start = len(points) // 10
    end = len(points) - len(points) // 10
    window = points[start:end]

    if not window:
        return None

    bounce_pt = max(window, key=lambda p: p.pixel_y)

    # Sanity: require that the point before and after it are both higher (lower pixel_y)
    idx = points.index(bounce_pt)
    if idx == 0 or idx == len(points) - 1:
        return None

    if points[idx - 1].pixel_y > bounce_pt.pixel_y or points[idx + 1].pixel_y > bounce_pt.pixel_y:
        return None

    return BounceEvent(
        frame_id=bounce_pt.frame_id,
        timestamp_ms=bounce_pt.timestamp_ms,
        world_x=bounce_pt.world_x,
        world_y=bounce_pt.world_y,
        pixel_x=bounce_pt.pixel_x,
        pixel_y=bounce_pt.pixel_y,
    )
