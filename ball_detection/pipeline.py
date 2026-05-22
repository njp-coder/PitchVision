from collections.abc import Iterator

from ball_detection.config import DetectionConfig
from ball_detection.detector import BallDetector
from ball_detection.schemas import BallDetection
from ball_detection.tracker import BallTracker
from video_ingestion.metadata import FramePacket


class DetectionPipeline:
    """Combines BallDetector + BallTracker into a single streaming pipeline."""

    def __init__(self, config: DetectionConfig | None = None) -> None:
        self.config = config or DetectionConfig()
        self.detector = BallDetector(self.config)
        self.tracker = BallTracker(self.config)

    def process(self, packets: Iterator[FramePacket]) -> Iterator[BallDetection]:
        """Process a stream of FramePackets, yielding BallDetection per tracked ball."""
        for packet in packets:
            raw_boxes = self.detector.detect(packet.frame)
            h, w = packet.frame.shape[:2]
            tracked = self.tracker.update(raw_boxes, (h, w))

            for track_id, bbox, is_confirmed in tracked:
                yield BallDetection(
                    frame_id=packet.frame_id,
                    timestamp_ms=packet.timestamp_ms,
                    track_id=track_id,
                    bbox=bbox,
                    is_confirmed=is_confirmed,
                )

    def reset(self) -> None:
        self.tracker.reset()
