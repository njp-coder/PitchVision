# Architecture

## System Overview

```
Video Input (file / RTSP stream)
         │
         ▼
┌─────────────────────┐
│   VideoIngestor     │  Frame extraction, resize, FPS control
│  (video_ingestion)  │
└────────┬────────────┘
         │ FramePacket stream
         ▼
┌─────────────────────┐
│  DetectionPipeline  │  YOLOv8 inference + ByteTrack
│  (ball_detection)   │
└────────┬────────────┘
         │ BallDetection stream
         ▼
┌─────────────────────┐
│  TrajectoryBuilder  │  Homography + Kalman smooth + bounce + speed
│ (trajectory_engine) │
└────────┬────────────┘
         │ TrajectoryResult objects
         ├──────────────────────────────┐
         ▼                              ▼
┌──────────────────┐        ┌──────────────────────┐
│ TrajectoryVisual │        │  PitchMapAnalyzer     │
│ annotated_out.mp4│        │  pitch_map.png        │
│                  │        │  session_report.json  │
└──────────────────┘        └──────────────────────┘
```

## API Server Mode (with --serve / Docker)

```
Browser → React Dashboard
              │
              ├── REST   → FastAPI (api_gateway)
              └── WS     → FastAPI (api_gateway)
                               │
                               ├── POST /jobs → Celery task enqueued
                               └── GET  /ws   → Redis Pub/Sub fan-out
                                                      │
                                               Celery Worker
                                               (runs full pipeline above)
```

## Module Responsibilities

| Module | Inputs | Outputs |
|--------|--------|---------|
| `video_ingestion` | Video file path | `FramePacket` iterator |
| `ball_detection` | `FramePacket` stream | `BallDetection` stream |
| `trajectory_engine` | `BallDetection` stream | `TrajectoryResult` list |
| `analytics_engine` | `TrajectoryResult` list | `SessionAnalytics` |
| `api_gateway` | HTTP / WS requests | JSON responses + WS events |
| `frontend_dashboard` | API calls + WS events | Visual dashboard |

## Data Contracts

All inter-module data flows via **Pydantic v2** models. Key types:

- `FramePacket` — a single decoded frame with metadata
- `BallDetection` — tracked ball position in a frame (with ByteTrack ID)
- `TrajectoryResult` — complete delivery: points + bounce + speed
- `SessionAnalytics` — aggregated session stats + pitch map

## Coordinate System

World coordinates origin = bowling crease centre.  
+Y = along pitch towards batting crease (0 → 20.12m).  
+X = across pitch width.

Speed estimation: `speed_kmh = (Δworld_dist / Δtime_s) × 3.6`  
Scale derived from homography mapping of pitch markings.
