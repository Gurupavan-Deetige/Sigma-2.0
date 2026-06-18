"""Tests for Sigma Security Phase 2."""

from __future__ import annotations

import pytest

from security import (
    ADMIN,
    EXECUTE,
    READ,
    WRITE,
    SecurityManager,
    User,
    grant_permission,
    has_permission,
    revoke_permission,
)


def test_user_identity_has_required_fields() -> None:
    user = User(username="admin", role="developer")

    assert user.username == "admin"
    assert user.role == "developer"
    assert user.created_at


def test_permission_helpers_grant_check_and_revoke() -> None:
    permissions: set[str] = set()

    grant_permission(permissions, READ)
    grant_permission(permissions, WRITE)
    assert has_permission(permissions, READ) is True
    assert has_permission(permissions, EXECUTE) is False

    revoke_permission(permissions, READ)
    assert has_permission(permissions, READ) is False


def test_permission_helpers_reject_unknown_permissions() -> None:
    with pytest.raises(ValueError, match="Unknown permission"):
        grant_permission(set(), "DELETE")


def test_security_manager_registers_users_and_checks_permissions() -> None:
    security_manager = SecurityManager()

    user = security_manager.register_user("admin", "developer")
    security_manager.grant_permission("admin", ADMIN)

    assert security_manager.get_user("admin") == user
    assert security_manager.list_users() == ["admin"]
    assert security_manager.has_permission("admin", ADMIN) is True

    security_manager.revoke_permission("admin", ADMIN)
    assert security_manager.has_permission("admin", ADMIN) is False


def test_security_manager_rejects_unknown_users_for_permissions() -> None:
    security_manager = SecurityManager()

    with pytest.raises(KeyError, match="not registered"):
        security_manager.has_permission("missing", READ)
