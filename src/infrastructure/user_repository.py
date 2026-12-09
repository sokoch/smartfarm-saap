"""SQLite-backed user repository. Minimal, thread-safe schema."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from src.domain.user import (
    Administrator,
    ExtensionOfficer,
    Farmer,
    User,
)


class UserRepository:
    """Persists users in SQLite. Role determines the concrete User subclass."""

    def __init__(self, db_path: str = "data/users.db") -> None:
        self.__db_path = Path(db_path)
        self.__db_path.parent.mkdir(parents=True, exist_ok=True)
        self.__init_schema()

    def __init_schema(self) -> None:
        with sqlite3.connect(self.__db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    role TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def add(self, user: User, password_hash: str) -> None:
        with sqlite3.connect(self.__db_path) as conn:
            conn.execute(
                "INSERT INTO users (user_id, username, email, role, password_hash, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    user.user_id,
                    user.username,
                    user.email,
                    user.role,
                    password_hash,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def find_by_username(self, username: str) -> Optional[tuple[User, str]]:
        with sqlite3.connect(self.__db_path) as conn:
            row = conn.execute(
                "SELECT user_id, username, email, role, password_hash "
                "FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if row is None:
            return None
        user_id, uname, email, role, pw_hash = row
        return self.__make_user(user_id, uname, email, role), pw_hash

    @staticmethod
    def __make_user(user_id: str, username: str, email: str, role: str) -> User:
        cls = {
            "farmer": Farmer,
            "extension_officer": ExtensionOfficer,
            "administrator": Administrator,
        }.get(role)
        if cls is None:
            raise ValueError(f"Unknown role: {role}")
        return cls(user_id=user_id, username=username, email=email)
