from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api_gateway.config import settings
from api_gateway.routers import analysis, health, jobs, stream, upload


@asynccontextmanager
async def lifespan(app: FastAPI):
    Path(settings.output_dir).mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="PitchVision API",
    description="Cricket ball tracking and analytics",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(jobs.router)
app.include_router(analysis.router)
app.include_router(stream.router)

# Serve output files (uploads + annotated videos)
output_path = Path(settings.output_dir)
output_path.mkdir(parents=True, exist_ok=True)
app.mount("/output", StaticFiles(directory=str(output_path)), name="output")
