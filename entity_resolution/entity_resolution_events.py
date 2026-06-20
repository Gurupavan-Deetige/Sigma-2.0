"""Sigma Protocol events for Entity Resolution Phase 8.5."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

ENTITY_RESOLVE_REQUESTED = "ENTITY_RESOLVE_REQUESTED"
ENTITY_RESOLVED = "ENTITY_RESOLVED"
ENTITY_NOT_FOUND = "ENTITY_NOT_FOUND"

ENTITY_RESOLUTION_EVENTS: tuple[str, ...] = (
    ENTITY_RESOLVE_REQUESTED,
    ENTITY_RESOLVED,
    ENTITY_NOT_FOUND,
)


def create_entity_resolution_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "EntityResolutionManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for entity resolution."""

    if event_name not in ENTITY_RESOLUTION_EVENTS:
        raise ValueError(f"Unknown entity resolution event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
