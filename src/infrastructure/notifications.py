"""Concrete NotificationService implementations (simulated delivery)."""
from datetime import datetime, timezone
from pathlib import Path

from src.domain.interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Prints notifications to stdout (for demo/console)."""

    def send(self, recipient: str, subject: str, message: str) -> bool:
        print(f"[ALERT -> {recipient}] {subject}: {message}")
        return True


class FileNotificationService(NotificationService):
    """Appends notifications to a log file (simulated SMS/email)."""

    def __init__(self, log_path: str = "alerts.log") -> None:
        self.__log_path = Path(log_path)

    def send(self, recipient: str, subject: str, message: str) -> bool:
        timestamp = datetime.now(timezone.utc).isoformat()
        line = f"{timestamp} | {recipient} | {subject} | {message}\n"
        with self.__log_path.open("a") as f:
            f.write(line)
        return True
