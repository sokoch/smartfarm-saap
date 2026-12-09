"""Concrete DataSource implementations. All share fetch_data() via ABC."""
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.domain.interfaces import DataSource


class WeatherAPISource(DataSource):
    """Reads a local JSON fixture that mimics a weather API response."""

    def __init__(self, fixture_path: str) -> None:
        self.__path = Path(fixture_path)

    @property
    def source_name(self) -> str:
        return "WeatherAPI"

    def fetch_data(self) -> list[dict[str, Any]]:
        if not self.__path.exists():
            raise FileNotFoundError(f"Weather fixture not found: {self.__path}")
        with self.__path.open() as f:
            raw = json.load(f)
        readings = []
        for item in raw.get("readings", []):
            readings.append({
                "timestamp": item["timestamp"],
                "source": self.source_name,
                "metric": item["metric"],
                "value": float(item["value"]),
                "location": item.get("location", "Kampala"),
            })
        return readings


class SoilSensorSource(DataSource):
    """Simulates a soil sensor with a random walk that tends to dry out."""

    def __init__(self, location: str = "Kampala", base_moisture: float = 35.0) -> None:
        self.__location = location
        self.__current = base_moisture

    @property
    def source_name(self) -> str:
        return "SoilSensor"

    def fetch_data(self) -> list[dict[str, Any]]:
        self.__current += random.uniform(-3.0, 1.5)
        self.__current = max(5.0, min(95.0, self.__current))
        return [{
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": self.source_name,
            "metric": "soil_moisture",
            "value": round(self.__current, 2),
            "location": self.__location,
        }]


class ManualEntrySource(DataSource):
    """Accepts readings entered by a human (e.g., via dashboard)."""

    def __init__(self) -> None:
        self.__pending: list[dict[str, Any]] = []

    @property
    def source_name(self) -> str:
        return "ManualEntry"

    def add_reading(self, metric: str, value: float, location: str = "Kampala") -> None:
        self.__pending.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": self.source_name,
            "metric": metric,
            "value": float(value),
            "location": location,
        })

    def fetch_data(self) -> list[dict[str, Any]]:
        out, self.__pending = self.__pending, []
        return out
