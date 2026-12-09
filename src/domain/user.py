"""User domain model. Demonstrates inheritance with role-specific subclasses."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone


class User(ABC):
    """Abstract base class for all SAAP users."""

    def __init__(self, user_id: str, username: str, email: str) -> None:
        self.__user_id = user_id
        self.__username = username
        self.__email = email
        self.__created_at = datetime.now(timezone.utc)

    @property
    def user_id(self) -> str:
        return self.__user_id

    @property
    def username(self) -> str:
        return self.__username

    @property
    def email(self) -> str:
        return self.__email

    @property
    def created_at(self) -> datetime:
        return self.__created_at

    @property
    @abstractmethod
    def role(self) -> str:
        """Human-readable role name. Must be implemented by subclasses."""
        raise NotImplementedError

    @abstractmethod
    def permissions(self) -> list[str]:
        """List of actions this role is allowed to perform."""
        raise NotImplementedError

    def has_permission(self, action: str) -> bool:
        """Check if this user is allowed to perform an action."""
        return action in self.permissions()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.__username}, role={self.role})"


class Farmer(User):
    """A small-scale farmer — uses the dashboard to view alerts and submit readings."""

    @property
    def role(self) -> str:
        return "farmer"

    def permissions(self) -> list[str]:
        return ["view_dashboard", "submit_reading", "view_own_alerts"]


class ExtensionOfficer(User):
    """An extension officer — can view multiple farmers and add recommendations."""

    @property
    def role(self) -> str:
        return "extension_officer"

    def permissions(self) -> list[str]:
        return [
            "view_dashboard",
            "submit_reading",
            "view_own_alerts",
            "view_all_farmers",
            "add_recommendation",
        ]


class Administrator(User):
    """A system administrator — full access."""

    @property
    def role(self) -> str:
        return "administrator"

    def permissions(self) -> list[str]:
        return [
            "view_dashboard",
            "submit_reading",
            "view_own_alerts",
            "view_all_farmers",
            "add_recommendation",
            "manage_users",
            "configure_thresholds",
        ]
