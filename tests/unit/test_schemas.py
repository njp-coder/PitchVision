from ball_detection.schemas import BallDetection, BoundingBox
from trajectory_engine.schemas import SpeedEstimate, TrajectoryResult


def test_bounding_box_center() -> None:
    bbox = BoundingBox(x1=100.0, y1=150.0, x2=120.0, y2=170.0, confidence=0.9)
    assert bbox.center == (110.0, 160.0)


def test_bounding_box_area() -> None:
    bbox = BoundingBox(x1=0.0, y1=0.0, x2=10.0, y2=20.0, confidence=0.8)
    assert bbox.area == 200.0


def test_ball_detection_center_coords(sample_detection: BallDetection) -> None:
    assert sample_detection.center_x == 110.0
    assert sample_detection.center_y == 160.0


def test_speed_estimate_serialization() -> None:
    s = SpeedEstimate(release_speed_kmh=130.5, post_bounce_speed_kmh=110.2, speed_reduction_pct=15.5)
    d = s.model_dump()
    assert d["release_speed_kmh"] == 130.5
    s2 = SpeedEstimate.model_validate(d)
    assert s2 == s


def test_trajectory_result_empty_bounce() -> None:
    result = TrajectoryResult(track_id=1, points=[], bounce=None, speed=None)
    assert result.bounce is None
    assert result.speed is None
