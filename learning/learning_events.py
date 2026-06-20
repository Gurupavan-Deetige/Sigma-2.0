"""Sigma Protocol events for the Sigma Learning System."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

LEARNING_STARTED = "LEARNING_STARTED"
LEARNING_EXPERIENCE_RECORDED = "LEARNING_EXPERIENCE_RECORDED"
LEARNING_PATTERN_DETECTED = "LEARNING_PATTERN_DETECTED"
LEARNING_HABIT_IDENTIFIED = "LEARNING_HABIT_IDENTIFIED"
LEARNING_PREFERENCE_STORED = "LEARNING_PREFERENCE_STORED"
LEARNING_WORKFLOW_LEARNED = "LEARNING_WORKFLOW_LEARNED"
LEARNING_FEEDBACK_RECEIVED = "LEARNING_FEEDBACK_RECEIVED"
LEARNING_COMPLETED = "LEARNING_COMPLETED"
LEARNING_ERROR = "LEARNING_ERROR"

LEARNING_EVENTS: tuple[str, ...] = (
    LEARNING_STARTED,
    LEARNING_EXPERIENCE_RECORDED,
    LEARNING_PATTERN_DETECTED,
    LEARNING_HABIT_IDENTIFIED,
    LEARNING_PREFERENCE_STORED,
    LEARNING_WORKFLOW_LEARNED,
    LEARNING_FEEDBACK_RECEIVED,
    LEARNING_COMPLETED,
    LEARNING_ERROR,
)


def create_learning_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "LearningManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for learning operations."""

    if event_name not in LEARNING_EVENTS:
        raise ValueError(f"Unknown learning event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
