"""Simple user identity objects for Sigma Security Phase 2."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class User:
    """A lightweight user identity with no password system yet."""

    username: str
    role: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not self.username.strip():
            raise ValueError("Username must not be empty.")

        if not self.role.strip():
            raise ValueError("User role must not be empty.")
