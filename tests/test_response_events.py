"""Tests for Sigma Response protocol events."""

from __future__ import annotations

import pytest

from protocol import PROTOCOL_VERSION, validate_event
from response import (
    RESPONSE_CONTEXT_SELECTED,
    RESPONSE_EVENTS,
    RESPONSE_GENERATED,
    RESPONSE_REQUEST_RECEIVED,
    create_response_event,
)


def test_response_event_is_protocol_compliant() -> None:
    event = create_response_event(
        RESPONSE_GENERATED,
        payload={
            "request_text": "What is my name?",
            "intent": "RETRIEVE_MEMORY",
            "response_text": "Your name is Gurupavan.",
        },
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == RESPONSE_GENERATED
    assert event["source"] == "ResponseManager"
    assert validate_event(event) is True


def test_response_events_list_contains_required_events() -> None:
    assert set(RESPONSE_EVENTS) == {
        RESPONSE_REQUEST_RECEIVED,
        RESPONSE_CONTEXT_SELECTED,
        RESPONSE_GENERATED,
    }


def test_response_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown response event"):
        create_response_event("RESPONSE_UNKNOWN", payload={})
