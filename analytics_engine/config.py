from dataclasses import dataclass, field


@dataclass
class AnalyticsConfig:
    # Bowling zone boundaries in metres from bowling crease (world_y)
    zone_boundaries: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            "yorker": (0.0, 1.2),
            "full": (1.2, 3.5),
            "good_length": (3.5, 6.0),
            "back_of_length": (6.0, 8.0),
            "short": (8.0, 10.0),
            "bouncer": (10.0, 25.0),
        }
    )
    heatmap_bins: int = 20
    heatmap_dpi: int = 100
