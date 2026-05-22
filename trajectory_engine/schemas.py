from pydantic import BaseModel


class TrajectoryPoint(BaseModel):
    frame_id: int
    timestamp_ms: float
    pixel_x: float
    pixel_y: float
    world_x: float  # metres, origin = bowling crease centre
    world_y: float  # metres along pitch (0 = bowling crease, 20.12 = batting crease)
    world_z: float = 0.0  # estimated height (Phase 2: monocular depth)


class BounceEvent(BaseModel):
    frame_id: int
    timestamp_ms: float
    world_x: float
    world_y: float
    pixel_x: float
    pixel_y: float


class SpeedEstimate(BaseModel):
    release_speed_kmh: float
    post_bounce_speed_kmh: float
    speed_reduction_pct: float


class TrajectoryResult(BaseModel):
    track_id: int
    points: list[TrajectoryPoint]
    bounce: BounceEvent | None = None
    speed: SpeedEstimate | None = None
    release_pixel: tuple[float, float] | None = None
    frame_start: int = 0
    frame_end: int = 0
