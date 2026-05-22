# API Reference

Base URL: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`

## Jobs

### POST /api/v1/jobs

Submit a video for analysis.

**Request body:**
```json
{
  "video_path": "/data/clip.mp4",
  "fps_override": 30
}
```

**Response (202):**
```json
{
  "job_id": "uuid4",
  "status": "queued",
  "progress_pct": 0.0
}
```

### GET /api/v1/jobs/{job_id}

Poll job status and progress.

**Response:**
```json
{
  "job_id": "...",
  "status": "processing",
  "progress_pct": 45.0,
  "error": null
}
```

Status values: `queued` | `processing` | `complete` | `failed`

## Analysis Results

### GET /api/v1/jobs/{job_id}/trajectory

Returns all tracked deliveries.

```json
{
  "job_id": "...",
  "deliveries": [
    {
      "track_id": 1,
      "points": [{ "frame_id": 0, "pixel_x": 320.0, "pixel_y": 100.0, "world_x": 0.5, "world_y": 2.0, ... }],
      "bounce": { "frame_id": 12, "world_x": 0.1, "world_y": 4.5, ... },
      "speed": { "release_speed_kmh": 128.5, "post_bounce_speed_kmh": 108.2, "speed_reduction_pct": 15.7 },
      "frame_start": 0,
      "frame_end": 24
    }
  ]
}
```

### GET /api/v1/jobs/{job_id}/pitch-map

Returns heatmap PNG (base64) and zone distribution.

```json
{
  "job_id": "...",
  "heatmap_png_b64": "iVBORw0KGgo...",
  "zone_distribution": { "yorker": 1, "full": 3, "good_length": 8, ... },
  "speed_stats": { "min_kmh": 110.0, "max_kmh": 135.0, "avg_kmh": 124.3, "median_kmh": 125.0 }
}
```

### GET /api/v1/jobs/{job_id}/analytics

Full `SessionAnalytics` object.

## WebSocket

### WS /ws/jobs/{job_id}/live

Connect after submitting a job for real-time frame events.

**Server → Client messages:**

```json
// Per frame (during processing)
{ "type": "frame", "frame_id": 42, "detections": [...] }

// Delivery completed
{ "type": "delivery_complete", "delivery": { ... TrajectoryResult ... } }

// Job finished
{ "type": "job_complete", "summary": { ... SessionAnalytics ... } }
```

## Health

### GET /healthz

```json
{ "status": "ok", "service": "pitchvision-api" }
```
