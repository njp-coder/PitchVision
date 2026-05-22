from trajectory_engine.bounce_detector import find_bounce


def test_finds_bounce_at_peak(sample_trajectory_points):
    bounce = find_bounce(sample_trajectory_points)
    assert bounce is not None
    # The parabola peaks at frame 10 (t=0.5 → i=9 or 10)
    assert 7 <= bounce.frame_id <= 12


def test_no_bounce_too_few_points() -> None:
    from trajectory_engine.schemas import TrajectoryPoint
    pts = [TrajectoryPoint(frame_id=i, timestamp_ms=i * 40.0, pixel_x=float(i), pixel_y=float(i), world_x=0.0, world_y=float(i)) for i in range(3)]
    assert find_bounce(pts) is None
