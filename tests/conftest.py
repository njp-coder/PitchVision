import numpy as np
import pytest

from ball_detection.schemas import BallDetection, BoundingBox
from trajectory_engine.schemas import TrajectoryPoint


@pytest.fixture
def sample_bbox() -> BoundingBox:
    return BoundingBox(x1=100.0, y1=150.0, x2=120.0, y2=170.0, confidence=0.9)


@pytest.fixture
def sample_detection(sample_bbox: BoundingBox) -> BallDetection:
    return BallDetection(
        frame_id=0,
        timestamp_ms=0.0,
        track_id=1,
        bbox=sample_bbox,
        is_confirmed=True,
    )


@pytest.fixture
def sample_frame() -> np.ndarray:
    return np.zeros((480, 640, 3), dtype=np.uint8)


@pytest.fixture
def sample_trajectory_points() -> list[TrajectoryPoint]:
    """Simulate a parabolic ball trajectory (release → bounce → rise)."""
    points = []
    for i in range(20):
        t = i / 19.0
        px = 200.0 + t * 300.0
        # Parabola: rises then falls (in image coords, y increases = downward)
        py = 100.0 + 200.0 * (4 * t * (1 - t))  # peak at t=0.5
        points.append(
            TrajectoryPoint(
                frame_id=i,
                timestamp_ms=i * 40.0,
                pixel_x=px,
                pixel_y=py,
                world_x=px * 0.01,
                world_y=i * 1.0,
            )
        )
    return points
