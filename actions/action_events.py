"""Sigma Protocol events for Sigma Action System Phase 10."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

ACTION_REQUESTED = "ACTION_REQUESTED"
ACTION_VALIDATED = "ACTION_VALIDATED"
ACTION_EXECUTED = "ACTION_EXECUTED"
ACTION_FAILED = "ACTION_FAILED"
ACTION_BLOCKED = "ACTION_BLOCKED"

ACTION_EVENTS: tuple[str, ...] = (
    ACTION_REQUESTED,
    ACTION_VALIDATED,
    ACTION_EXECUTED,
    ACTION_FAILED,
    ACTION_BLOCKED,
)


def create_action_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "ActionManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for action operations."""

    if event_name not in ACTION_EVENTS:
        raise ValueError(f"Unknown action event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
