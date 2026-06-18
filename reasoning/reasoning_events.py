"""Sigma Protocol events for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

REASONING_STARTED = "REASONING_STARTED"
REASONING_COMPLETED = "REASONING_COMPLETED"
REASONING_INFERENCE_CREATED = "REASONING_INFERENCE_CREATED"
REASONING_LIMIT_REACHED = "REASONING_LIMIT_REACHED"
REASONING_CYCLE_DETECTED = "REASONING_CYCLE_DETECTED"

REASONING_EVENTS: tuple[str, ...] = (
    REASONING_STARTED,
    REASONING_COMPLETED,
    REASONING_INFERENCE_CREATED,
    REASONING_LIMIT_REACHED,
    REASONING_CYCLE_DETECTED,
)


def create_reasoning_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "ReasoningManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for a reasoning operation."""

    if event_name not in REASONING_EVENTS:
        raise ValueError(f"Unknown reasoning event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
