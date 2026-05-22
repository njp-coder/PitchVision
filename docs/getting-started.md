# Getting Started

## Prerequisites

- Python 3.10+
- Node.js 18+ (for dashboard)
- Docker & Docker Compose (for full stack)

## Quick Start (CLI only)

```bash
git clone https://github.com/your-org/pitchvision
cd pitchvision

pip install -r requirements.txt
python models/download_weights.py

python run.py --video your_clip.mp4
```

**Output files** in `output/`:
- `annotated_<name>.mp4` — video with trajectory overlay
- `pitch_map_<name>.png` — bowling heatmap
- `session_report_<name>.json` — full JSON analytics

## Full Stack with Docker

```bash
cp .env.example .env
docker compose up
```

- API: http://localhost:8000
- Dashboard: http://localhost:3000
- API docs: http://localhost:8000/docs

## Development Setup

```bash
pip install -r requirements-dev.txt

# Frontend
cd frontend_dashboard
npm install
npm run dev   # starts at http://localhost:3000

# API (in separate terminal)
uvicorn api_gateway.main:app --reload

# Celery worker (in separate terminal)
celery -A api_gateway.workers.celery_app worker --loglevel=info

# Redis (required for full stack)
docker run -p 6379:6379 redis:7-alpine
```

## Running Tests

```bash
pytest tests/unit/ -v
pytest tests/unit/ tests/integration/ -v
pytest -m smoke   # inference smoke test (requires model download)
```

## Fine-tuning the Model

See [model-training.md](model-training.md) for dataset download and training steps.
