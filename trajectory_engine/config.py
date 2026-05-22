from dataclasses import dataclass


# Standard cricket pitch dimensions (metres)
PITCH_LENGTH_M = 20.12   # bowling crease to batting crease
PITCH_WIDTH_M = 3.66     # full width; usable corridor ~1.83m each side of centre


@dataclass
class TrajectoryConfig:
    pitch_length_m: float = PITCH_LENGTH_M
    pitch_width_m: float = PITCH_WIDTH_M
    fps: float = 25.0
    # Smoothing
    savgol_window: int = 7   # must be odd
    savgol_poly: int = 2
    # Minimum detections to attempt trajectory fitting
    min_points: int = 5
    # Delivery ends when ball goes N frames without detection
    max_gap_frames: int = 10
