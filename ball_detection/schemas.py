from pydantic import BaseModel, Field, computed_field


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float = Field(ge=0.0, le=1.0)

    @computed_field  # type: ignore[misc]
    @property
    def center(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)

    @computed_field  # type: ignore[misc]
    @property
    def area(self) -> float:
        return (self.x2 - self.x1) * (self.y2 - self.y1)


class BallDetection(BaseModel):
    frame_id: int
    timestamp_ms: float
    track_id: int
    bbox: BoundingBox
    is_confirmed: bool = True  # ByteTrack confirmed vs tentative

    @computed_field  # type: ignore[misc]
    @property
    def center_x(self) -> float:
        return self.bbox.center[0]

    @computed_field  # type: ignore[misc]
    @property
    def center_y(self) -> float:
        return self.bbox.center[1]
