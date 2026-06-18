"""Tests for Sigma Language protocol events."""

from __future__ import annotations

import pytest

from language import (
    LANGUAGE_ENTITY_EXTRACTED,
    LANGUAGE_EVENTS,
    LANGUAGE_INPUT_RECEIVED,
    LANGUAGE_INTENT_DETECTED,
    LANGUAGE_PROCESSING_COMPLETED,
    create_language_event,
)
from protocol import PROTOCOL_VERSION, validate_event


def test_language_event_is_protocol_compliant() -> None:
    event = create_language_event(
        LANGUAGE_INTENT_DETECTED,
        payload={"intent": "STORE_MEMORY", "confidence": 1.0},
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == LANGUAGE_INTENT_DETECTED
    assert event["source"] == "LanguageManager"
    assert validate_event(event) is True


def test_language_events_list_contains_required_events() -> None:
    assert set(LANGUAGE_EVENTS) == {
        LANGUAGE_INPUT_RECEIVED,
        LANGUAGE_INTENT_DETECTED,
        LANGUAGE_ENTITY_EXTRACTED,
        LANGUAGE_PROCESSING_COMPLETED,
    }


def test_language_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown language event"):
        create_language_event("LANGUAGE_UNKNOWN", payload={})
