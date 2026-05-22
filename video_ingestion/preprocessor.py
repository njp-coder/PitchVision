import cv2
import numpy as np


def letterbox(
    frame: np.ndarray,
    target_width: int = 640,
    target_height: int = 640,
    fill_color: tuple[int, int, int] = (114, 114, 114),
) -> tuple[np.ndarray, float, tuple[int, int]]:
    """Resize with aspect-ratio preservation and pad to target size.

    Returns (padded_frame, scale, (pad_w, pad_h)).
    """
    h, w = frame.shape[:2]
    scale = min(target_width / w, target_height / h)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    pad_w = (target_width - new_w) // 2
    pad_h = (target_height - new_h) // 2

    padded = cv2.copyMakeBorder(
        resized, pad_h, pad_h, pad_w, pad_w, cv2.BORDER_CONSTANT, value=fill_color
    )
    return padded, scale, (pad_w, pad_h)


def resize_to_width(frame: np.ndarray, width: int) -> np.ndarray:
    h, w = frame.shape[:2]
    scale = width / w
    new_h = int(h * scale)
    return cv2.resize(frame, (width, new_h), interpolation=cv2.INTER_LINEAR)
