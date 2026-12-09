"""Tests for user authentication and role permissions."""
from src.application.user_service import UserService
from src.domain.user import Farmer, Administrator
from src.infrastructure.user_repository import UserRepository


def make_service(tmp_path):
    return UserService(UserRepository(str(tmp_path / "users.db")))


def test_register_and_login_success(tmp_path):
    svc = make_service(tmp_path)
    svc.register("alice", "a@example.com", "pw123")
    user = svc.login("alice", "pw123")
    assert user is not None
    assert user.username == "alice"
    assert user.role == "farmer"


def test_login_with_wrong_password_returns_none(tmp_path):
    svc = make_service(tmp_path)
    svc.register("alice", "a@example.com", "pw123")
    assert svc.login("alice", "wrong") is None


def test_duplicate_username_raises(tmp_path):
    svc = make_service(tmp_path)
    svc.register("alice", "a@example.com", "pw123")
    try:
        svc.register("alice", "other@example.com", "pw")
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


def test_role_based_permissions(tmp_path):
    svc = make_service(tmp_path)
    svc.register("farmer1", "f@example.com", "pw", role="farmer")
    svc.register("admin1", "ad@example.com", "pw", role="administrator")
    farmer = svc.login("farmer1", "pw")
    admin = svc.login("admin1", "pw")
    assert not farmer.has_permission("manage_users")
    assert admin.has_permission("manage_users")
    assert isinstance(farmer, Farmer)
    assert isinstance(admin, Administrator)
