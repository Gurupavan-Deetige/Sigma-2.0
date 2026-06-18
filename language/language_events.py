"""Sigma Protocol events for Sigma Language Understanding Phase 6."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

LANGUAGE_INPUT_RECEIVED = "LANGUAGE_INPUT_RECEIVED"
LANGUAGE_INTENT_DETECTED = "LANGUAGE_INTENT_DETECTED"
LANGUAGE_ENTITY_EXTRACTED = "LANGUAGE_ENTITY_EXTRACTED"
LANGUAGE_PROCESSING_COMPLETED = "LANGUAGE_PROCESSING_COMPLETED"

LANGUAGE_EVENTS: tuple[str, ...] = (
    LANGUAGE_INPUT_RECEIVED,
    LANGUAGE_INTENT_DETECTED,
    LANGUAGE_ENTITY_EXTRACTED,
    LANGUAGE_PROCESSING_COMPLETED,
)


def create_language_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "LanguageManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for language processing."""

    if event_name not in LANGUAGE_EVENTS:
        raise ValueError(f"Unknown language event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
