"""Security manager for Sigma Security Phase 2."""

from __future__ import annotations

from security.auth import User
from security.permissions import (
    PermissionSet,
    grant_permission,
    has_permission,
    revoke_permission,
)


class SecurityManager:
    """Register users and manage simple permissions."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}
        self._permissions: dict[str, PermissionSet] = {}

    def register_user(self, username: str, role: str) -> User:
        """Register and return a user identity."""

        if username in self._users:
            raise ValueError(f"User '{username}' is already registered.")

        user = User(username=username, role=role)
        self._users[username] = user
        self._permissions[username] = set()
        return user

    def get_user(self, username: str) -> User | None:
        """Return a user by username, or None if missing."""

        return self._users.get(username)

    def list_users(self) -> list[str]:
        """Return registered usernames in registration order."""

        return list(self._users.keys())

    def grant_permission(self, username: str, permission: str) -> None:
        """Grant a permission to a registered user."""

        permissions = self._get_permissions_for_user(username)
        grant_permission(permissions, permission)

    def revoke_permission(self, username: str, permission: str) -> None:
        """Remove a permission from a registered user."""

        permissions = self._get_permissions_for_user(username)
        revoke_permission(permissions, permission)

    def has_permission(self, username: str, permission: str) -> bool:
        """Return whether a registered user has a permission."""

        permissions = self._get_permissions_for_user(username)
        return has_permission(permissions, permission)

    def _get_permissions_for_user(self, username: str) -> PermissionSet:
        if username not in self._users:
            raise KeyError(f"User '{username}' is not registered.")

        return self._permissions[username]
