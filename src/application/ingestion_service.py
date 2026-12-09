"""Orchestrates data sources (polymorphism in action)."""
from typing import Any

from src.domain.interfaces import DataSource


class IngestionService:
    """Pulls from all registered sources uniformly."""

    def __init__(self) -> None:
        self.__sources: list[DataSource] = []

    def register(self, source: DataSource) -> None:
        self.__sources.append(source)

    @property
    def sources(self) -> tuple[DataSource, ...]:
        """Read-only view of registered sources."""
        return tuple(self.__sources)

    def collect_all(self) -> list[dict[str, Any]]:
        all_readings: list[dict[str, Any]] = []
        for source in self.__sources:
            try:
                all_readings.extend(source.fetch_data())
            except Exception as exc:  # exception handling requirement
                print(f"[ingest] {source.source_name} failed: {exc}")
        return all_readings
