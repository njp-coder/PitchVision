import numpy as np
import supervision as sv

from ball_detection.config import DetectionConfig
from ball_detection.schemas import BoundingBox


class BallTracker:
    """Wraps supervision.ByteTrack to maintain consistent track IDs across frames."""

    def __init__(self, config: DetectionConfig) -> None:
        self.config = config
        self._tracker = sv.ByteTrack(
            track_activation_threshold=config.track_thresh,
            lost_track_buffer=config.track_buffer,
            minimum_matching_threshold=config.match_thresh,
        )

    def update(
        self, boxes: list[BoundingBox], frame_shape: tuple[int, int]
    ) -> list[tuple[int, BoundingBox, bool]]:
        """Update tracker state. Returns list of (track_id, bbox, is_confirmed)."""
        if not boxes:
            return []

        xyxy = np.array([[b.x1, b.y1, b.x2, b.y2] for b in boxes])
        confidence = np.array([b.confidence for b in boxes])
        class_ids = np.zeros(len(boxes), dtype=int)

        detections = sv.Detections(
            xyxy=xyxy,
            confidence=confidence,
            class_id=class_ids,
        )
        tracked = self._tracker.update_with_detections(detections)

        results: list[tuple[int, BoundingBox, bool]] = []
        for i in range(len(tracked)):
            x1, y1, x2, y2 = tracked.xyxy[i]
            conf = float(tracked.confidence[i]) if tracked.confidence is not None else 1.0
            track_id = int(tracked.tracker_id[i])
            bbox = BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2, confidence=conf)
            results.append((track_id, bbox, True))

        return results

    def reset(self) -> None:
        self._tracker.reset()
