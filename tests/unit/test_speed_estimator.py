from trajectory_engine.homography import HomographyEstimator
from trajectory_engine.schemas import BounceEvent, TrajectoryPoint
from trajectory_engine.speed_estimator import estimate_speed


def _make_points(n: int, fps: float = 25.0) -> list[TrajectoryPoint]:
    return [
        TrajectoryPoint(
            frame_id=i,
            timestamp_ms=i * (1000.0 / fps),
            pixel_x=float(i * 10),
            pixel_y=100.0,
            world_x=float(i) * 0.5,
            world_y=float(i) * 1.0,
        )
        for i in range(n)
    ]


def test_speed_estimate_no_bounce() -> None:
    pts = _make_points(15)
    h = HomographyEstimator()
    result = estimate_speed(pts, None, 25.0, h)
    assert result is not None
    assert result.release_speed_kmh > 0


def test_speed_estimate_with_bounce() -> None:
    pts = _make_points(20)
    bounce = BounceEvent(
        frame_id=10, timestamp_ms=400.0,
        world_x=5.0, world_y=10.0, pixel_x=100.0, pixel_y=100.0,
    )
    h = HomographyEstimator()
    result = estimate_speed(pts, bounce, 25.0, h)
    assert result is not None
    assert result.release_speed_kmh > 0
    assert result.post_bounce_speed_kmh > 0


def test_speed_estimate_too_few_points() -> None:
    pts = _make_points(3)
    h = HomographyEstimator()
    result = estimate_speed(pts, None, 25.0, h)
    assert result is None
