from pydantic import BaseModel


class ZoneDistribution(BaseModel):
    yorker: int = 0
    full: int = 0
    good_length: int = 0
    back_of_length: int = 0
    short: int = 0
    bouncer: int = 0
    unknown: int = 0

    @property
    def total(self) -> int:
        return (
            self.yorker + self.full + self.good_length
            + self.back_of_length + self.short + self.bouncer + self.unknown
        )


class BounceLocation(BaseModel):
    world_x: float
    world_y: float
    zone: str


class PitchMap(BaseModel):
    bounce_locations: list[BounceLocation]
    heatmap_png_b64: str = ""  # base64-encoded PNG


class SpeedStats(BaseModel):
    min_kmh: float = 0.0
    max_kmh: float = 0.0
    avg_kmh: float = 0.0
    median_kmh: float = 0.0


class SessionAnalytics(BaseModel):
    total_deliveries: int
    pitch_map: PitchMap
    zone_distribution: ZoneDistribution
    speed_stats: SpeedStats
