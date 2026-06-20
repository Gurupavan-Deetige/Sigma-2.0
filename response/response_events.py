"""Sigma Protocol events for Sigma Response System Phase 7."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

RESPONSE_REQUEST_RECEIVED = "RESPONSE_REQUEST_RECEIVED"
RESPONSE_CONTEXT_SELECTED = "RESPONSE_CONTEXT_SELECTED"
RESPONSE_GENERATED = "RESPONSE_GENERATED"

RESPONSE_EVENTS: tuple[str, ...] = (
    RESPONSE_REQUEST_RECEIVED,
    RESPONSE_CONTEXT_SELECTED,
    RESPONSE_GENERATED,
)


def create_response_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "ResponseManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for response generation."""

    if event_name not in RESPONSE_EVENTS:
        raise ValueError(f"Unknown response event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
