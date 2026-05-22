from video_ingestion.config import IngestionConfig
from video_ingestion.metadata import VideoMetadata


def test_video_metadata_duration() -> None:
    meta = VideoMetadata(fps=25.0, width=1280, height=720, total_frames=250)
    assert meta.duration_s == 10.0


def test_video_metadata_zero_fps() -> None:
    meta = VideoMetadata(fps=0.0, width=640, height=480, total_frames=100)
    assert meta.duration_s == 0.0


def test_ingestion_config_defaults() -> None:
    cfg = IngestionConfig()
    assert cfg.target_fps is None
    assert cfg.resize_width == 640
