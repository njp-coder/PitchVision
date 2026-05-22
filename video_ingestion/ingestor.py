from collections.abc import Iterator

from video_ingestion.config import IngestionConfig
from video_ingestion.metadata import FramePacket, VideoMetadata
from video_ingestion.preprocessor import resize_to_width
from video_ingestion.sources.file_source import FileVideoSource


class VideoIngestor:
    def __init__(self, config: IngestionConfig | None = None) -> None:
        self.config = config or IngestionConfig()

    def ingest(self, source: FileVideoSource) -> Iterator[FramePacket]:
        """Yields FramePacket objects for each (optionally subsampled) frame."""
        meta = source.get_metadata()
        effective_fps = self.config.target_fps or meta.fps

        # Compute skip factor if caller wants a lower fps than source
        skip = 0
        if self.config.target_fps and self.config.target_fps < meta.fps:
            skip = max(0, round(meta.fps / self.config.target_fps) - 1)

        effective_meta = VideoMetadata(
            fps=effective_fps,
            width=self.config.resize_width or meta.width,
            height=meta.height,
            total_frames=meta.total_frames,
        )

        for frame_id, timestamp_ms, frame in source.read_frames(skip_frames=skip):
            if self.config.resize_width:
                frame = resize_to_width(frame, self.config.resize_width)
            yield FramePacket(
                frame_id=frame_id,
                timestamp_ms=timestamp_ms,
                frame=frame,
                video_metadata=effective_meta,
            )
