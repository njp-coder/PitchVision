from pathlib import Path

import numpy as np

from ball_detection.color_detector import ColorBallDetector
from ball_detection.config import DetectionConfig
from ball_detection.schemas import BoundingBox


class BallDetector:
    """Wraps a YOLOv8 model to detect cricket balls in a single frame.

    When the base COCO model finds no sports ball, automatically falls back to
    the HSV color detector so the pipeline produces detections without fine-tuned
    weights.
    """

    def __init__(self, config: DetectionConfig) -> None:
        self.config = config
        self._model = self._load_model()
        self._color_detector = ColorBallDetector()
        self._is_base_model = "cricket" not in self.config.model_path

    def _load_model(self) -> object:
        from ultralytics import YOLO

        weights = Path(self.config.model_path)
        if not weights.exists():
            print(f"[WARNING] Weights not found at {weights}. Using base yolov8n.pt")
            return YOLO("yolov8n.pt")
        return YOLO(str(weights))

    # COCO class 32 = sports ball. Used when running the base (non-fine-tuned) model.
    _COCO_BALL_CLASS = 32

    def detect(self, frame: np.ndarray) -> list[BoundingBox]:
        """Run inference on a single BGR frame, return cricket ball detections.

        Falls back to HSV color detection when YOLO (base model) finds nothing,
        enabling the pipeline to work before fine-tuned weights are available.
        """
        classes = [self._COCO_BALL_CLASS] if self._is_base_model else None

        results = self._model.predict(
            frame,
            conf=self.config.conf_threshold,
            iou=self.config.iou_threshold,
            imgsz=self.config.imgsz,
            device=self.config.device,
            classes=classes,
            verbose=False,
        )
        boxes: list[BoundingBox] = []
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                boxes.append(BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2, confidence=conf))

        # Color fallback: use HSV detector when YOLO misses the ball
        if not boxes and self._is_base_model:
            boxes = self._color_detector.detect(frame)

        return boxes
