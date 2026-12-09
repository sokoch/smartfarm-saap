"""Password hashing using stdlib hashlib (PBKDF2-HMAC-SHA256)."""
import hashlib
import hmac
import os
from typing import Final

_SALT_BYTES: Final[int] = 16
_ITERATIONS: Final[int] = 200_000


def hash_password(password: str) -> str:
    """Return a salted, iterated hash of the password as 'salt_hex$hash_hex'."""
    salt = os.urandom(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return salt.hex() + "$" + digest.hex()


def verify_password(password: str, stored: str) -> bool:
    """Check a plaintext password against a stored 'salt_hex$hash_hex' string."""
    try:
        salt_hex, expected_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(expected_hex)
    except (ValueError, AttributeError):
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return hmac.compare_digest(actual, expected)
