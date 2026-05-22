"""Per-delivery and per-session stat aggregation helpers."""

from trajectory_engine.schemas import TrajectoryResult


def delivery_summary(traj: TrajectoryResult) -> dict:
    return {
        "track_id": traj.track_id,
        "frame_start": traj.frame_start,
        "frame_end": traj.frame_end,
        "num_points": len(traj.points),
        "bounce_zone": None,
        "release_speed_kmh": traj.speed.release_speed_kmh if traj.speed else None,
        "post_bounce_speed_kmh": traj.speed.post_bounce_speed_kmh if traj.speed else None,
        "bounce_world_x": traj.bounce.world_x if traj.bounce else None,
        "bounce_world_y": traj.bounce.world_y if traj.bounce else None,
    }
