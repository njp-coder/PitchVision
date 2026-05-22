from analytics_engine.config import AnalyticsConfig


class ZoneClassifier:
    def __init__(self, config: AnalyticsConfig | None = None) -> None:
        self.config = config or AnalyticsConfig()

    def classify(self, world_y: float) -> str:
        for zone, (lo, hi) in self.config.zone_boundaries.items():
            if lo <= world_y < hi:
                return zone
        return "unknown"
