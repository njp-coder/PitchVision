from dataclasses import dataclass


@dataclass
class DetectionConfig:
    model_path: str = "models/weights/yolov8n.pt"
    conf_threshold: float = 0.25
    iou_threshold: float = 0.45
    device: str = "cpu"  # "cpu", "cuda", "mps"
    imgsz: int = 640
    # ByteTrack params
    track_thresh: float = 0.35
    track_buffer: int = 30
    match_thresh: float = 0.8
