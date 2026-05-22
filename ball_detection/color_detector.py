"""HSV color-based cricket ball detector.

Used as a fallback when a fine-tuned YOLO model is not available.
Detects red/pink cricket balls by color segmentation + circularity filtering.
"""

import cv2
import numpy as np

from ball_detection.schemas import BoundingBox


# HSV ranges that cover red, bright-red, and faded/pink cricket balls
_RANGES = [
    # Bright red (low hue)
    (np.array([0, 80, 80]), np.array([12, 255, 235])),
    # Bright red (high hue, wraps around)
    (np.array([165, 80, 80]), np.array([180, 255, 235])),
    # Faded / used pink ball (magenta-pink)
    (np.array([140, 25, 90]), np.array([175, 180, 235])),
]

_MIN_AREA = 35
_MAX_AREA = 2500
_MIN_RADIUS = 3
_MAX_RADIUS = 20
_MIN_CIRCULARITY = 0.35
_MIN_ASPECT = 0.45


class ColorBallDetector:
    """Detects cricket ball via HSV color + circularity — no model required."""

    def detect(self, frame: np.ndarray) -> list[BoundingBox]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
        for lo, hi in _RANGES:
            mask |= cv2.inRange(hsv, lo, hi)

        # Small morphological open removes single-pixel noise
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes: list[BoundingBox] = []
        for c in contours:
            area = cv2.contourArea(c)
            if area < _MIN_AREA or area > _MAX_AREA:
                continue

            perimeter = cv2.arcLength(c, True)
            if perimeter < 1e-6:
                continue
            circularity = 4 * np.pi * area / (perimeter ** 2)
            if circularity < _MIN_CIRCULARITY:
                continue

            x, y, w, h = cv2.boundingRect(c)
            aspect = min(w, h) / (max(w, h) + 1e-6)
            if aspect < _MIN_ASPECT:
                continue

            (cx, cy), r = cv2.minEnclosingCircle(c)
            if r < _MIN_RADIUS or r > _MAX_RADIUS:
                continue

            # Confidence proxy: weighted circularity + aspect ratio
            conf = float(min(0.90, circularity * 0.65 + aspect * 0.35))

            pad = int(r * 0.3)
            boxes.append(BoundingBox(
                x1=float(x - pad),
                y1=float(y - pad),
                x2=float(x + w + pad),
                y2=float(y + h + pad),
                confidence=conf,
            ))

        # Return the single highest-confidence candidate to avoid tracker confusion
        boxes.sort(key=lambda b: b.confidence, reverse=True)
        return boxes[:1]
