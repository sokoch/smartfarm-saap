"""Rule-based analytics and recommendations."""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.domain.interfaces import RecommendationEngine
from src.domain.value_objects import Alert


class RuleBasedRecommendationEngine(RecommendationEngine):
    """Applies rules from config/rules.json to incoming readings."""

    def __init__(self, rules_path: str = "config/rules.json") -> None:
        with Path(rules_path).open() as f:
            self.__rules = json.load(f)

    def recommend(self, readings: list[dict[str, Any]]) -> list[dict[str, Any]]:
        alerts: list[Alert] = []
        soil = [r for r in readings if r["metric"] == "soil_moisture"]
        humidity = [r for r in readings if r["metric"] == "humidity"]
        temp = [r for r in readings if r["metric"] == "temperature"]
        now = datetime.now(timezone.utc)

        # Drought stress: sustained low soil moisture
        if soil:
            threshold = self.__rules["drought_stress"]["soil_moisture_threshold"]
            n = self.__rules["drought_stress"]["consecutive_readings"]
            low = [r for r in soil if r["value"] < threshold]
            if len(low) >= n:
                alerts.append(Alert(
                    severity="critical",
                    category="drought",
                    message=(
                        f"Soil moisture below {threshold}% for {len(low)} "
                        f"readings. Irrigate now."
                    ),
                    timestamp=now,
                ))

        # Irrigation recommendation: latest reading below threshold
        if soil:
            irrigate_below = self.__rules["irrigation"]["irrigate_recommended_below"]
            latest = soil[-1]["value"]
            if latest < irrigate_below:
                alerts.append(Alert(
                    severity="warning",
                    category="irrigation",
                    message=(
                        f"Soil moisture {latest}% is below {irrigate_below}%. "
                        "Consider irrigating."
                    ),
                    timestamp=now,
                ))

        # Pest risk: high humidity + moderate temperature
        if humidity and temp:
            h = self.__rules["pest_risk"]["humidity_high"]
            tmin = self.__rules["pest_risk"]["temp_min"]
            tmax = self.__rules["pest_risk"]["temp_max"]
            recent_h = humidity[-1]["value"]
            recent_t = temp[-1]["value"]
            if recent_h > h and tmin <= recent_t <= tmax:
                alerts.append(Alert(
                    severity="warning",
                    category="pest",
                    message=(
                        f"High humidity ({recent_h}%) and temp ({recent_t}°C) "
                        "favour pests. Scout fields."
                    ),
                    timestamp=now,
                ))

        return [
            {"severity": a.severity, "category": a.category,
             "message": a.message, "timestamp": a.timestamp.isoformat()}
            for a in alerts
        ]
