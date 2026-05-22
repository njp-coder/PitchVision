# Homography Calibration

Homography maps pixel coordinates → real-world metres on the pitch plane.
This is required for accurate speed estimation and pitch maps.

## Default calibration

PitchVision ships with a default homography calibrated for a standard
side-on broadcast camera at 1280×720. It works well for IPL/international
broadcast clips but may need recalibration for:
- Phone camera footage
- Low-angle or end-on cameras
- Non-standard pitch markings

## Custom calibration

Identify 4 known world points visible in a reference frame. The easiest
are the crease lines (drawn in white on the pitch).

```python
import numpy as np
from trajectory_engine.homography import HomographyEstimator
import json

# World coords (metres): [bowling crease centre, edge, batting crease centre, edge]
world_pts = np.array([
    [0.0, 0.0],
    [1.22, 0.0],
    [0.0, 20.12],
    [1.22, 20.12],
], dtype=np.float32)

# Click the matching pixel coordinates in your reference frame
pixel_pts = np.array([
    [px1, py1],
    [px2, py2],
    [px3, py3],
    [px4, py4],
], dtype=np.float32)

h = HomographyEstimator(pixel_points=pixel_pts, world_points=world_pts)

# Save for reuse
json.dump({
    "pixel_points": pixel_pts.tolist(),
    "world_points": world_pts.tolist()
}, open("homography.json", "w"))

# Load later
h2 = HomographyEstimator.from_json("homography.json")
```

## Coordinate system

- Origin: bowling crease centre
- +Y: along pitch towards batting crease (0 → 20.12 m)
- +X: across pitch width (±1.83 m = half-width)
- Z: estimated height (Phase 2)
