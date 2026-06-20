"""Sigma Protocol events for Sigma Planning System Phase 9."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

PLAN_CREATED = "PLAN_CREATED"
PLAN_UPDATED = "PLAN_UPDATED"
PLAN_COMPLETED = "PLAN_COMPLETED"
PLAN_FAILED = "PLAN_FAILED"

PLANNING_EVENTS: tuple[str, ...] = (
    PLAN_CREATED,
    PLAN_UPDATED,
    PLAN_COMPLETED,
    PLAN_FAILED,
)


def create_planning_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "PlanningManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for planning operations."""

    if event_name not in PLANNING_EVENTS:
        raise ValueError(f"Unknown planning event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
