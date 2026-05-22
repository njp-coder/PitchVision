import numpy as np
from scipy.signal import savgol_filter


def smooth_trajectory(
    values: list[float],
    window: int = 7,
    poly: int = 2,
) -> list[float]:
    """Apply Savitzky-Golay smoothing. Falls back to raw values if too few points."""
    if len(values) < window:
        return values
    smoothed = savgol_filter(values, window_length=window, polyorder=poly)
    return smoothed.tolist()
