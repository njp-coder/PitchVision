"""Homography-based pixel ↔ world-coordinate mapping.

Default calibration is for a standard broadcast side-on camera.
Use calibrate.py CLI to generate a custom homography.json for other angles.

World coordinate system:
  Origin: bowling crease centre
  +Y: along pitch towards batting crease (0 → 20.12 m)
  +X: across pitch width
"""

import json
from pathlib import Path

import cv2
import numpy as np

# Four pitch-crease corners in world coordinates (metres)
_DEFAULT_WORLD_POINTS = np.array(
    [
        [0.0, 0.0],       # bowling crease centre
        [1.22, 0.0],      # bowling crease right edge
        [0.0, 20.12],     # batting crease centre
        [1.22, 20.12],    # batting crease right edge
    ],
    dtype=np.float32,
)

# Corresponding pixel coordinates for a 1280×720 broadcast frame (approximate defaults)
_DEFAULT_PIXEL_POINTS = np.array(
    [
        [320.0, 600.0],
        [420.0, 600.0],
        [640.0, 120.0],
        [740.0, 120.0],
    ],
    dtype=np.float32,
)


class HomographyEstimator:
    def __init__(
        self,
        pixel_points: np.ndarray | None = None,
        world_points: np.ndarray | None = None,
    ) -> None:
        px = pixel_points if pixel_points is not None else _DEFAULT_PIXEL_POINTS
        wl = world_points if world_points is not None else _DEFAULT_WORLD_POINTS
        self._H, _ = cv2.findHomography(px, wl)
        self._H_inv, _ = cv2.findHomography(wl, px)

    @classmethod
    def from_json(cls, path: str | Path) -> "HomographyEstimator":
        data = json.loads(Path(path).read_text())
        return cls(
            pixel_points=np.array(data["pixel_points"], dtype=np.float32),
            world_points=np.array(data["world_points"], dtype=np.float32),
        )

    def pixel_to_world(self, px: float, py: float) -> tuple[float, float]:
        """Map a pixel (px, py) to world coordinates (x_m, y_m)."""
        pt = np.array([[[px, py]]], dtype=np.float32)
        world = cv2.perspectiveTransform(pt, self._H)
        return float(world[0, 0, 0]), float(world[0, 0, 1])

    def world_to_pixel(self, wx: float, wy: float) -> tuple[float, float]:
        """Map world (wx, wy) back to pixel coordinates."""
        pt = np.array([[[wx, wy]]], dtype=np.float32)
        pixel = cv2.perspectiveTransform(pt, self._H_inv)
        return float(pixel[0, 0, 0]), float(pixel[0, 0, 1])

    def metres_per_pixel(self, reference_px: tuple[float, float] = (640.0, 360.0)) -> float:
        """Approximate scale factor at a reference pixel (for speed estimation)."""
        wx0, wy0 = self.pixel_to_world(*reference_px)
        wx1, wy1 = self.pixel_to_world(reference_px[0] + 1, reference_px[1])
        return float(np.sqrt((wx1 - wx0) ** 2 + (wy1 - wy0) ** 2))
