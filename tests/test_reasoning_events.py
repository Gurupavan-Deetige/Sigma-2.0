"""Tests for Sigma Reasoning protocol events."""

from __future__ import annotations

import pytest

from protocol import PROTOCOL_VERSION, validate_event
from reasoning import (
    REASONING_COMPLETED,
    REASONING_CYCLE_DETECTED,
    REASONING_EVENTS,
    REASONING_INFERENCE_CREATED,
    REASONING_LIMIT_REACHED,
    REASONING_STARTED,
    create_reasoning_event,
)


def test_reasoning_event_is_protocol_compliant() -> None:
    event = create_reasoning_event(
        REASONING_INFERENCE_CREATED,
        payload={"conclusion": "Dog IS_A LivingThing"},
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == REASONING_INFERENCE_CREATED
    assert event["source"] == "ReasoningManager"
    assert validate_event(event) is True


def test_reasoning_events_list_contains_required_events() -> None:
    assert set(REASONING_EVENTS) == {
        REASONING_STARTED,
        REASONING_COMPLETED,
        REASONING_INFERENCE_CREATED,
        REASONING_LIMIT_REACHED,
        REASONING_CYCLE_DETECTED,
    }


def test_reasoning_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown reasoning event"):
        create_reasoning_event("REASONING_UNKNOWN", payload={})
