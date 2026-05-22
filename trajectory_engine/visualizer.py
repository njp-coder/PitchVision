"""Draws trajectory overlays onto video frames using OpenCV."""

import cv2
import numpy as np

from trajectory_engine.schemas import TrajectoryResult


# Colour palette (BGR)
_TRAIL_COLOR = (0, 255, 255)      # yellow
_BOUNCE_COLOR = (0, 128, 255)     # orange
_RELEASE_COLOR = (0, 255, 0)      # green
_SPEED_COLOR = (255, 255, 255)    # white


class TrajectoryVisualizer:
    def __init__(self, trail_length: int = 30) -> None:
        self.trail_length = trail_length

    def annotate_frame(
        self,
        frame: np.ndarray,
        trajectories: list[TrajectoryResult],
        current_frame_id: int,
    ) -> np.ndarray:
        """Return a copy of frame with trajectory overlays drawn."""
        out = frame.copy()

        for traj in trajectories:
            # Only draw points up to current_frame_id
            visible = [
                p for p in traj.points
                if p.frame_id <= current_frame_id
                and p.frame_id >= current_frame_id - self.trail_length
            ]
            if len(visible) < 2:
                continue

            # Draw fading trail
            for i in range(1, len(visible)):
                alpha = i / len(visible)
                color = tuple(int(c * alpha) for c in _TRAIL_COLOR)
                pt1 = (int(visible[i - 1].pixel_x), int(visible[i - 1].pixel_y))
                pt2 = (int(visible[i].pixel_x), int(visible[i].pixel_y))
                cv2.line(out, pt1, pt2, color, thickness=2, lineType=cv2.LINE_AA)

            # Draw current ball position
            last = visible[-1]
            cv2.circle(out, (int(last.pixel_x), int(last.pixel_y)), 6, _TRAIL_COLOR, -1)

            # Draw bounce point if it has been reached
            if traj.bounce and traj.bounce.frame_id <= current_frame_id:
                bx, by = int(traj.bounce.pixel_x), int(traj.bounce.pixel_y)
                cv2.drawMarker(
                    out, (bx, by), _BOUNCE_COLOR,
                    markerType=cv2.MARKER_CROSS, markerSize=16, thickness=2,
                )

            # Draw release point
            if traj.release_pixel:
                rx, ry = int(traj.release_pixel[0]), int(traj.release_pixel[1])
                cv2.circle(out, (rx, ry), 5, _RELEASE_COLOR, -1)

            # Speed overlay
            if traj.speed and traj.speed.release_speed_kmh > 0:
                text = f"{traj.speed.release_speed_kmh:.0f} km/h"
                cv2.putText(
                    out, text,
                    (int(last.pixel_x) + 10, int(last.pixel_y) - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, _SPEED_COLOR, 2, cv2.LINE_AA,
                )

        return out

    def write_annotated_video(
        self,
        frames: list[np.ndarray],
        trajectories: list[TrajectoryResult],
        output_path: str,
        fps: float = 25.0,
    ) -> None:
        if not frames:
            return
        import subprocess
        import tempfile
        import os

        h, w = frames[0].shape[:2]

        # Write raw frames to a temp file, then re-encode to H.264 for browser compatibility
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            tmp_path = tmp.name

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(tmp_path, fourcc, fps, (w, h))
        try:
            for i, frame in enumerate(frames):
                annotated = self.annotate_frame(frame, trajectories, i)
                writer.write(annotated)
        finally:
            writer.release()

        # Re-encode to H.264 so browsers can play it inline
        result = subprocess.run(
            [
                "ffmpeg", "-y", "-i", tmp_path,
                "-vcodec", "libx264", "-crf", "23",
                "-preset", "fast", "-pix_fmt", "yuv420p",
                output_path,
            ],
            capture_output=True,
        )
        os.unlink(tmp_path)
        if result.returncode != 0:
            # ffmpeg not available — fall back to raw mp4v file
            import shutil
            shutil.copy(tmp_path if os.path.exists(tmp_path) else output_path, output_path)
