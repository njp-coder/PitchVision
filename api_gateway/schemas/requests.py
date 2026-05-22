from pydantic import BaseModel


class JobCreateRequest(BaseModel):
    video_path: str
    fps_override: float | None = None
    model_path: str | None = None
