"""Conversation processing results for Sigma Conversation Layer Phase 8."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ConversationResult:
    """Result returned after processing a conversation turn."""

    session_id: str
    user_message: str
    response_text: str
    state: str
    context: dict[str, Any] = field(default_factory=dict)
    summary: str = ""
    success: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.session_id, str) or not self.session_id.strip():
            raise ValueError("Conversation result session_id must not be empty.")

        if not isinstance(self.user_message, str) or not self.user_message.strip():
            raise ValueError("Conversation result user_message must not be empty.")

        if not isinstance(self.response_text, str) or not self.response_text.strip():
            raise ValueError("Conversation result response_text must not be empty.")

        if not isinstance(self.state, str) or not self.state.strip():
            raise ValueError("Conversation result state must not be empty.")

        if not isinstance(self.context, dict):
            raise ValueError("Conversation result context must be a dictionary.")

        if not isinstance(self.summary, str):
            raise ValueError("Conversation result summary must be a string.")

        if not isinstance(self.success, bool):
            raise ValueError("Conversation result success must be a boolean.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the conversation result."""

        return {
            "session_id": self.session_id,
            "user_message": self.user_message,
            "response_text": self.response_text,
            "state": self.state,
            "context": self.context,
            "summary": self.summary,
            "success": self.success,
        }
