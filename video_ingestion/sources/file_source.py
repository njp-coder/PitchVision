from pathlib import Path
from typing import Iterator

import cv2

from video_ingestion.metadata import FramePacket, VideoMetadata


class FileVideoSource:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if not self.path.exists():
            raise FileNotFoundError(f"Video file not found: {self.path}")

    def get_metadata(self) -> VideoMetadata:
        cap = cv2.VideoCapture(str(self.path))
        try:
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            return VideoMetadata(fps=fps, width=width, height=height, total_frames=total_frames)
        finally:
            cap.release()

    def read_frames(self, skip_frames: int = 0) -> Iterator[tuple[int, float, object]]:
        """Yields (frame_id, timestamp_ms, frame) tuples."""
        cap = cv2.VideoCapture(str(self.path))
        meta = self.get_metadata()
        frame_id = 0
        read_count = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if skip_frames > 0 and read_count % (skip_frames + 1) != 0:
                    read_count += 1
                    continue
                timestamp_ms = (frame_id / meta.fps) * 1000.0
                yield frame_id, timestamp_ms, frame
                frame_id += 1
                read_count += 1
        finally:
            cap.release()
