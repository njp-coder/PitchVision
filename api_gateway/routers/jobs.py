from fastapi import APIRouter, HTTPException

from api_gateway.schemas.requests import JobCreateRequest
from api_gateway.schemas.responses import JobResponse
from api_gateway.services.job_service import JobService

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])
_svc = JobService()


@router.post("", response_model=JobResponse, status_code=202)
async def create_job(req: JobCreateRequest) -> JobResponse:
    return _svc.create_job(req.video_path, req.fps_override)


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: str) -> JobResponse:
    job = _svc.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
