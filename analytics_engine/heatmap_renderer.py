"""Render bounce locations as a matplotlib heatmap on a pitch diagram."""

import base64
import io
import matplotlib
matplotlib.use("Agg")  # non-interactive backend — required in forked workers on macOS
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from analytics_engine.config import AnalyticsConfig
from trajectory_engine.config import PITCH_LENGTH_M, PITCH_WIDTH_M


def render_pitch_heatmap(
    world_xs: list[float],
    world_ys: list[float],
    config: AnalyticsConfig | None = None,
) -> str:
    """Return base64-encoded PNG of the pitch heatmap."""
    cfg = config or AnalyticsConfig()

    fig, ax = plt.subplots(figsize=(4, 8), dpi=cfg.heatmap_dpi)
    ax.set_facecolor("#2d5a1b")  # cricket pitch green

    # Pitch rectangle
    pitch_rect = patches.Rectangle(
        (-PITCH_WIDTH_M / 2, 0), PITCH_WIDTH_M, PITCH_LENGTH_M,
        linewidth=1, edgecolor="white", facecolor="#c8a96e",
    )
    ax.add_patch(pitch_rect)

    # Crease lines
    for y in [0.0, 1.22, PITCH_LENGTH_M - 1.22, PITCH_LENGTH_M]:
        ax.axhline(y, color="white", linewidth=0.8, alpha=0.7)

    # Heatmap overlay
    if world_xs and world_ys:
        h, xedges, yedges = np.histogram2d(
            world_xs, world_ys,
            bins=cfg.heatmap_bins,
            range=[[-PITCH_WIDTH_M / 2, PITCH_WIDTH_M / 2], [0, PITCH_LENGTH_M]],
        )
        ax.pcolormesh(
            xedges, yedges, h.T,
            cmap="hot", alpha=0.65,
            vmin=0, vmax=max(1, h.max()),
        )
        ax.scatter(world_xs, world_ys, color="white", s=20, alpha=0.5, zorder=5)

    ax.set_xlim(-PITCH_WIDTH_M / 2 - 0.5, PITCH_WIDTH_M / 2 + 0.5)
    ax.set_ylim(-1, PITCH_LENGTH_M + 1)
    ax.set_xlabel("Width (m)")
    ax.set_ylabel("Length (m)")
    ax.set_title("Bowling Pitch Map")
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")
