"""Permission helpers for Sigma Security Phase 2."""

from __future__ import annotations

from typing import Final

READ: Final[str] = "READ"
WRITE: Final[str] = "WRITE"
EXECUTE: Final[str] = "EXECUTE"
ADMIN: Final[str] = "ADMIN"

VALID_PERMISSIONS: Final[set[str]] = {READ, WRITE, EXECUTE, ADMIN}
PermissionSet = set[str]


def has_permission(permissions: PermissionSet, permission: str) -> bool:
    """Return whether a permission set contains a permission."""

    _validate_permission(permission)
    return permission in permissions


def grant_permission(permissions: PermissionSet, permission: str) -> PermissionSet:
    """Grant a permission and return the updated permission set."""

    _validate_permission(permission)
    permissions.add(permission)
    return permissions


def revoke_permission(permissions: PermissionSet, permission: str) -> PermissionSet:
    """Revoke a permission and return the updated permission set."""

    _validate_permission(permission)
    permissions.discard(permission)
    return permissions


def _validate_permission(permission: str) -> None:
    if permission not in VALID_PERMISSIONS:
        valid = ", ".join(sorted(VALID_PERMISSIONS))
        raise ValueError(f"Unknown permission '{permission}'. Valid permissions: {valid}")
