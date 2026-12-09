"""Unit tests for the rule-based recommendation engine."""
from src.application.analytics_service import RuleBasedRecommendationEngine


def make_reading(metric: str, value: float) -> dict:
    return {
        "timestamp": "2026-10-01T00:00:00",
        "source": "test",
        "metric": metric,
        "value": value,
        "location": "Kampala",
    }


def test_drought_alert_triggers_on_sustained_low_moisture():
    engine = RuleBasedRecommendationEngine("config/rules.json")
    readings = [make_reading("soil_moisture", 10.0) for _ in range(3)]
    recs = engine.recommend(readings)
    assert any(r["category"] == "drought" for r in recs)
    assert any(r["severity"] == "critical" for r in recs)


def test_irrigation_warning_triggers_on_single_low_reading():
    engine = RuleBasedRecommendationEngine("config/rules.json")
    recs = engine.recommend([make_reading("soil_moisture", 25.0)])
    assert any(r["category"] == "irrigation" for r in recs)


def test_pest_risk_triggers_on_humidity_and_temperature():
    engine = RuleBasedRecommendationEngine("config/rules.json")
    readings = [
        make_reading("humidity", 85.0),
        make_reading("temperature", 27.0),
    ]
    recs = engine.recommend(readings)
    assert any(r["category"] == "pest" for r in recs)


def test_no_alerts_when_all_conditions_healthy():
    engine = RuleBasedRecommendationEngine("config/rules.json")
    readings = [
        make_reading("soil_moisture", 50.0),
        make_reading("humidity", 60.0),
        make_reading("temperature", 22.0),
    ]
    assert engine.recommend(readings) == []


def test_drought_does_not_trigger_on_single_low_reading():
    """Guards against false positives: one low reading != drought."""
    engine = RuleBasedRecommendationEngine("config/rules.json")
    recs = engine.recommend([make_reading("soil_moisture", 10.0)])
    assert not any(r["category"] == "drought" for r in recs)
