"""User service — registration, login, and role checks."""
from typing import Optional

from src.domain.user import (
    Administrator,
    ExtensionOfficer,
    Farmer,
    User,
)
from src.infrastructure.auth import hash_password, verify_password
from src.infrastructure.user_repository import UserRepository

_ROLE_MAP = {
    "farmer": Farmer,
    "extension_officer": ExtensionOfficer,
    "administrator": Administrator,
}


class UserService:
    """High-level authentication and user management."""

    def __init__(self, repository: Optional[UserRepository] = None) -> None:
        self.__repo = repository or UserRepository()

    def register(
        self, username: str, email: str, password: str, role: str = "farmer"
    ) -> User:
        if role not in _ROLE_MAP:
            raise ValueError(f"Invalid role: {role}")
        if self.__repo.find_by_username(username) is not None:
            raise ValueError(f"Username already exists: {username}")
        user = _ROLE_MAP[role](
            user_id=f"{role}-{username}",
            username=username,
            email=email,
        )
        self.__repo.add(user, hash_password(password))
        return user

    def login(self, username: str, password: str) -> Optional[User]:
        found = self.__repo.find_by_username(username)
        if found is None:
            return None
        user, pw_hash = found
        if not verify_password(password, pw_hash):
            return None
        return user
