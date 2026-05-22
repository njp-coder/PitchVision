from pathlib import Path

from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel

from api_gateway.config import settings

router = APIRouter(prefix="/api/v1", tags=["upload"])

CHUNK_SIZE = 4 * 1024 * 1024  # 4 MB chunks — keeps event loop responsive


class UploadResponse(BaseModel):
    filename: str
    server_path: str


@router.post("/upload", response_model=UploadResponse)
async def upload_video(file: UploadFile = File(...)) -> UploadResponse:
    upload_dir = Path(settings.output_dir) / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    dest = upload_dir / file.filename
    with dest.open("wb") as f:
        while True:
            chunk = await file.read(CHUNK_SIZE)
            if not chunk:
                break
            f.write(chunk)

    return UploadResponse(filename=file.filename, server_path=str(dest.resolve()))
