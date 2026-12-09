"""Immutable value objects used across SAAP."""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Threshold:
    """A named numeric boundary with a comparison direction."""
    name: str
    value: float
    direction: str  # "below" or "above"

    def is_breached(self, reading: float) -> bool:
        if self.direction == "below":
            return reading < self.value
        if self.direction == "above":
            return reading > self.value
        raise ValueError(f"Invalid direction: {self.direction}")


@dataclass(frozen=True)
class Alert:
    """A triggered warning ready for notification."""
    severity: str       # "info", "warning", "critical"
    category: str       # "drought", "pest", "irrigation"
    message: str
    timestamp: datetime
