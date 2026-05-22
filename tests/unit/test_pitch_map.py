from analytics_engine.bowling_zones import ZoneClassifier
from analytics_engine.config import AnalyticsConfig


def test_zone_classification() -> None:
    clf = ZoneClassifier()
    assert clf.classify(0.5) == "yorker"
    assert clf.classify(2.0) == "full"
    assert clf.classify(4.5) == "good_length"
    assert clf.classify(7.0) == "back_of_length"
    assert clf.classify(9.0) == "short"
    assert clf.classify(12.0) == "bouncer"
    assert clf.classify(30.0) == "unknown"


def test_zone_classification_boundaries() -> None:
    clf = ZoneClassifier()
    assert clf.classify(0.0) == "yorker"
    assert clf.classify(1.2) == "full"
    assert clf.classify(3.5) == "good_length"
