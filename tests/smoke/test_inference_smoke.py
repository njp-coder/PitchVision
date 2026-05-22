"""Smoke test: load YOLOv8 model and run inference on a single synthetic frame."""

import numpy as np
import pytest


@pytest.mark.smoke
def test_yolo_loads_and_infers() -> None:
    from ball_detection.config import DetectionConfig
    from ball_detection.detector import BallDetector

    cfg = DetectionConfig(device="cpu", conf_threshold=0.01)
    detector = BallDetector(cfg)

    frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    boxes = detector.detect(frame)
    # Result should be a list (may be empty on random noise — that's fine)
    assert isinstance(boxes, list)
