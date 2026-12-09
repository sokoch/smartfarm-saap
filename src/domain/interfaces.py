"""Abstract contracts for SAAP. Defines the 'shape' of pluggable components."""
from abc import ABC, abstractmethod
from typing import Any


class DataSource(ABC):
    """Any component that can supply farm data."""

    @abstractmethod
    def fetch_data(self) -> list[dict[str, Any]]:
        """Return a list of raw reading dicts."""
        raise NotImplementedError

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Human-readable identifier for this source."""
        raise NotImplementedError


class NotificationService(ABC):
    """Any component that can deliver an alert to a user."""

    @abstractmethod
    def send(self, recipient: str, subject: str, message: str) -> bool:
        """Deliver a notification. Return True on success."""
        raise NotImplementedError


class RecommendationEngine(ABC):
    """Any component that turns readings into actionable advice."""

    @abstractmethod
    def recommend(self, readings: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Return a list of recommendation dicts."""
        raise NotImplementedError
