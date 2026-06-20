"""Sigma Protocol events for Sigma Conversation Layer Phase 8."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

CONVERSATION_STARTED = "CONVERSATION_STARTED"
CONVERSATION_MESSAGE_ADDED = "CONVERSATION_MESSAGE_ADDED"
CONVERSATION_CONTEXT_UPDATED = "CONVERSATION_CONTEXT_UPDATED"
CONVERSATION_ENDED = "CONVERSATION_ENDED"

CONVERSATION_EVENTS: tuple[str, ...] = (
    CONVERSATION_STARTED,
    CONVERSATION_MESSAGE_ADDED,
    CONVERSATION_CONTEXT_UPDATED,
    CONVERSATION_ENDED,
)


def create_conversation_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "ConversationManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for a conversation operation."""

    if event_name not in CONVERSATION_EVENTS:
        raise ValueError(f"Unknown conversation event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
