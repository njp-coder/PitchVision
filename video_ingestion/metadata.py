from dataclasses import dataclass, field
import numpy as np


@dataclass
class VideoMetadata:
    fps: float
    width: int
    height: int
    total_frames: int
    duration_s: float = field(init=False)

    def __post_init__(self) -> None:
        self.duration_s = self.total_frames / self.fps if self.fps > 0 else 0.0


@dataclass
class FramePacket:
    frame_id: int
    timestamp_ms: float
    frame: np.ndarray  # (H, W, 3) BGR
    video_metadata: VideoMetadata
