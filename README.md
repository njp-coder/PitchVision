# PitchVision

**Open-source cricket ball tracking and analytics framework.**

Track ball trajectory, estimate speed, detect bounce points, and generate pitch maps — from a single camera video.

```bash
python run.py --video clip.mp4
# → output/annotated_clip.mp4  (trajectory + speed overlay)
# → output/pitch_map.png       (bowling heatmap)
# → output/session_report.json (full analytics)
```

## What It Does

| Feature | Description |
|---------|-------------|
| Ball Detection | YOLOv8 + ByteTrack — frame-by-frame tracking |
| Trajectory | Ball path with Kalman smoothing + bounce detection |
| Speed | Release speed & post-bounce speed (km/h) via homography |
| Pitch Map | Heatmap of bounce locations by bowling zone |
| Dashboard | Live React dashboard with Canvas overlays |

## Quick Start

```bash
# 1. Clone
git clone https://github.com/your-org/pitchvision
cd pitchvision

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download model weights
python models/download_weights.py

# 4. Run on a video
python run.py --video your_clip.mp4

# 5. (Optional) Start full stack with dashboard
docker compose up
# → API at http://localhost:8000
# → Dashboard at http://localhost:3000
```

## Architecture

```
Video Input
    │
    ▼
VideoIngestor (frame extraction)
    │
    ▼
DetectionPipeline (YOLOv8 + ByteTrack)
    │
    ▼
TrajectoryBuilder (homography + speed + bounce)
    │
    ├──► TrajectoryVisualizer ──► annotated_output.mp4
    │
    └──► PitchMapAnalyzer ──► pitch_map.png + session_report.json
```

For the full API server mode, the pipeline runs in a **Celery worker**, with results streamed to the **React dashboard** via **WebSocket**.

## Modules

| Module | Responsibility |
|--------|---------------|
| `video_ingestion/` | Frame extraction from video files / streams |
| `ball_detection/` | YOLOv8 inference + ByteTrack multi-object tracking |
| `trajectory_engine/` | Homography, speed estimation, bounce detection, visualisation |
| `analytics_engine/` | Pitch maps, bowling zone classification, session stats |
| `api_gateway/` | FastAPI REST + WebSocket server + Celery workers |
| `frontend_dashboard/` | React + Tailwind dashboard with live Canvas overlays |
| `models/` | Weights download + fine-tuning scripts |

## Running with Docker

```bash
cp .env.example .env
docker compose up
```

## Model Training

See [docs/model-training.md](docs/model-training.md) for fine-tuning on your own cricket footage.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). PRs welcome.

## License

Apache 2.0
