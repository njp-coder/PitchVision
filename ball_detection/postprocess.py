from ball_detection.schemas import BoundingBox


def filter_by_size(
    boxes: list[BoundingBox],
    min_area: float = 50.0,
    max_area: float = 5000.0,
) -> list[BoundingBox]:
    """Discard detections that are implausibly small or large for a cricket ball."""
    return [b for b in boxes if min_area <= b.area <= max_area]


def filter_by_aspect_ratio(
    boxes: list[BoundingBox],
    max_ratio: float = 2.5,
) -> list[BoundingBox]:
    """Discard detections that are highly non-square (unlikely to be a cricket ball)."""
    result = []
    for b in boxes:
        w = b.x2 - b.x1
        h = b.y2 - b.y1
        if h == 0:
            continue
        ratio = w / h
        if 1 / max_ratio <= ratio <= max_ratio:
            result.append(b)
    return result
