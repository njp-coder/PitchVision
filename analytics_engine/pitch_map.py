from analytics_engine.bowling_zones import ZoneClassifier
from analytics_engine.config import AnalyticsConfig
from analytics_engine.heatmap_renderer import render_pitch_heatmap
from analytics_engine.schemas import BounceLocation, PitchMap, SessionAnalytics, SpeedStats, ZoneDistribution
from trajectory_engine.schemas import TrajectoryResult


class PitchMapAnalyzer:
    def __init__(self, config: AnalyticsConfig | None = None) -> None:
        self.config = config or AnalyticsConfig()
        self._classifier = ZoneClassifier(self.config)

    def analyze(self, trajectories: list[TrajectoryResult]) -> SessionAnalytics:
        bounce_locations: list[BounceLocation] = []
        zone_counts: dict[str, int] = {z: 0 for z in self.config.zone_boundaries}
        zone_counts["unknown"] = 0
        speeds: list[float] = []

        for traj in trajectories:
            if traj.bounce:
                zone = self._classifier.classify(traj.bounce.world_y)
                bounce_locations.append(
                    BounceLocation(
                        world_x=traj.bounce.world_x,
                        world_y=traj.bounce.world_y,
                        zone=zone,
                    )
                )
                zone_counts[zone] = zone_counts.get(zone, 0) + 1

            if traj.speed and traj.speed.release_speed_kmh > 0:
                speeds.append(traj.speed.release_speed_kmh)

        world_xs = [b.world_x for b in bounce_locations]
        world_ys = [b.world_y for b in bounce_locations]
        heatmap_b64 = render_pitch_heatmap(world_xs, world_ys, self.config)

        import statistics
        speed_stats = SpeedStats(
            min_kmh=round(min(speeds), 1) if speeds else 0.0,
            max_kmh=round(max(speeds), 1) if speeds else 0.0,
            avg_kmh=round(statistics.mean(speeds), 1) if speeds else 0.0,
            median_kmh=round(statistics.median(speeds), 1) if speeds else 0.0,
        )

        return SessionAnalytics(
            total_deliveries=len(trajectories),
            pitch_map=PitchMap(bounce_locations=bounce_locations, heatmap_png_b64=heatmap_b64),
            zone_distribution=ZoneDistribution(**zone_counts),
            speed_stats=speed_stats,
        )
