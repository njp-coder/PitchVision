from fastapi import APIRouter, HTTPException

from api_gateway.schemas.responses import AnalyticsResponse, PitchMapResponse, TrajectoryResponse
from api_gateway.services.job_service import JobService
from analytics_engine.schemas import SessionAnalytics
from trajectory_engine.schemas import TrajectoryResult

router = APIRouter(prefix="/api/v1/jobs", tags=["analysis"])
_svc = JobService()


def _require_result(job_id: str) -> dict:
    result = _svc.get_result(job_id)
    if result is None:
        job = _svc.get_job(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")
        raise HTTPException(status_code=202, detail=f"Job status: {job.status}")
    return result


@router.get("/{job_id}/trajectory", response_model=TrajectoryResponse)
async def get_trajectory(job_id: str) -> TrajectoryResponse:
    result = _require_result(job_id)
    deliveries = [TrajectoryResult.model_validate(t) for t in result["trajectories"]]
    return TrajectoryResponse(job_id=job_id, deliveries=deliveries)


@router.get("/{job_id}/pitch-map", response_model=PitchMapResponse)
async def get_pitch_map(job_id: str) -> PitchMapResponse:
    result = _require_result(job_id)
    analytics = SessionAnalytics.model_validate(result["analytics"])
    return PitchMapResponse(
        job_id=job_id,
        heatmap_png_b64=analytics.pitch_map.heatmap_png_b64,
        zone_distribution=analytics.zone_distribution.model_dump(),
        speed_stats=analytics.speed_stats.model_dump(),
    )


@router.get("/{job_id}/analytics", response_model=AnalyticsResponse)
async def get_analytics(job_id: str) -> AnalyticsResponse:
    result = _require_result(job_id)
    analytics = SessionAnalytics.model_validate(result["analytics"])
    return AnalyticsResponse(job_id=job_id, analytics=analytics)
