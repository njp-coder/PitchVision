# Contributing to PitchVision

Thank you for your interest! Here's how to get started.

## Setup

```bash
git clone https://github.com/your-org/pitchvision
cd pitchvision
pip install -r requirements-dev.txt
```

## Code Style

- **Python**: `ruff` for linting, `black` for formatting, `mypy` for type checks
- **TypeScript**: strict mode, no `any`

```bash
ruff check .
ruff format .
mypy ball_detection/ trajectory_engine/ analytics_engine/ api_gateway/
```

## Testing

```bash
pytest tests/unit/ -v                        # fast unit tests
pytest tests/unit/ tests/integration/ -v    # full test suite
pytest -m smoke                              # inference smoke test
```

All PRs must pass the full CI pipeline before merging.

## Adding a New Module

1. Create a directory under the project root
2. Add `__init__.py` exposing the public interface
3. Add `config.py` and `schemas.py` (Pydantic v2)
4. Add unit tests in `tests/unit/test_<module>.py`
5. Update `docs/architecture.md`

## Pull Requests

- Branch from `main`
- One feature / fix per PR
- Include tests
- Update docs if the public API changes
- PR title format: `feat: ...` / `fix: ...` / `docs: ...`

## Reporting Issues

Open a GitHub Issue with:
- PitchVision version
- Python version
- Sample video (if detection-related)
- Full error traceback
