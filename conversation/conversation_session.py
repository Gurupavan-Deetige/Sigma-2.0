"""Conversation session models for Sigma Conversation Layer Phase 8."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

SESSION_ACTIVE = "active"
SESSION_ENDED = "ended"
VALID_SESSION_STATES: tuple[str, ...] = (SESSION_ACTIVE, SESSION_ENDED)


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class ConversationSession:
    """A persisted conversation session and its current state."""

    id: str
    created_at: str = field(default_factory=current_timestamp)
    updated_at: str = field(default_factory=current_timestamp)
    state: str = SESSION_ACTIVE
    summary: str = ""
    context: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        session_id: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> "ConversationSession":
        """Create a new active conversation session."""

        timestamp = current_timestamp()
        return cls(
            id=session_id or str(uuid4()),
            created_at=timestamp,
            updated_at=timestamp,
            state=SESSION_ACTIVE,
            summary="",
            context=context or {},
        )

    def touch(self) -> None:
        """Update the session's last modified timestamp."""

        self.updated_at = current_timestamp()

    def end(self) -> None:
        """Mark the session as ended."""

        self.state = SESSION_ENDED
        self.touch()

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Conversation session ID must not be empty.")

        if not isinstance(self.created_at, str) or not self.created_at.strip():
            raise ValueError("Conversation created_at must not be empty.")

        if not isinstance(self.updated_at, str) or not self.updated_at.strip():
            raise ValueError("Conversation updated_at must not be empty.")

        if self.state not in VALID_SESSION_STATES:
            valid = ", ".join(VALID_SESSION_STATES)
            raise ValueError(f"Conversation state must be one of: {valid}.")

        if not isinstance(self.summary, str):
            raise ValueError("Conversation summary must be a string.")

        if not isinstance(self.context, dict):
            raise ValueError("Conversation context must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the session."""

        return {
            "id": self.id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "state": self.state,
            "summary": self.summary,
            "context": self.context,
        }
