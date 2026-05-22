import json
import uuid

import redis

from api_gateway.config import settings
from api_gateway.schemas.responses import JobResponse


class JobService:
    def __init__(self) -> None:
        self._redis = redis.from_url(settings.redis_url)

    def create_job(self, video_path: str, fps_override: float | None = None) -> JobResponse:
        from api_gateway.workers.analysis_worker import run_analysis

        job_id = str(uuid.uuid4())
        self._redis.hset(f"job:{job_id}", mapping={"status": "queued", "progress_pct": 0.0})
        run_analysis.delay(job_id, video_path, fps_override)
        return JobResponse(job_id=job_id, status="queued")

    def get_job(self, job_id: str) -> JobResponse | None:
        data = self._redis.hgetall(f"job:{job_id}")
        if not data:
            return None
        return JobResponse(
            job_id=job_id,
            status=data.get(b"status", b"unknown").decode(),
            progress_pct=float(data.get(b"progress_pct", 0)),
            error=data.get(b"error", b"").decode() or None,
        )

    def get_result(self, job_id: str) -> dict | None:
        raw = self._redis.hget(f"job:{job_id}", "result")
        if not raw:
            return None
        return json.loads(raw)
