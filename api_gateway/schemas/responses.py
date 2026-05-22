from pydantic import BaseModel

from analytics_engine.schemas import SessionAnalytics
from trajectory_engine.schemas import TrajectoryResult


class JobResponse(BaseModel):
    job_id: str
    status: str  # queued | processing | complete | failed
    progress_pct: float = 0.0
    error: str | None = None


class TrajectoryResponse(BaseModel):
    job_id: str
    deliveries: list[TrajectoryResult]


class PitchMapResponse(BaseModel):
    job_id: str
    heatmap_png_b64: str
    zone_distribution: dict
    speed_stats: dict


class AnalyticsResponse(BaseModel):
    job_id: str
    analytics: SessionAnalytics
