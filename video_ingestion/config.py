from dataclasses import dataclass, field


@dataclass
class IngestionConfig:
    target_fps: float | None = None  # None = use source fps
    max_queue_size: int = 32
    resize_width: int | None = 640
    resize_height: int | None = None  # preserves aspect ratio when only width given
    skip_frames: int = 0  # process every N+1 frames (0 = all)
