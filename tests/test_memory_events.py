"""Tests for Sigma Memory protocol events."""

from __future__ import annotations

import pytest

from memory import (
    MEMORY_ARCHIVED,
    MEMORY_EVENTS,
    MEMORY_DECAY_APPLIED,
    MEMORY_RESTORED,
    MEMORY_STORE,
    MemoryType,
    create_memory_event,
    memory_payload,
)
from protocol import PROTOCOL_VERSION, validate_event


def test_memory_event_is_protocol_compliant() -> None:
    event = create_memory_event(
        MEMORY_STORE,
        payload=memory_payload("memory-1", MemoryType.STM),
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == MEMORY_STORE
    assert event["source"] == "MemoryManager"
    assert event["payload"] == {
        "memory_id": "memory-1",
        "memory_type": "STM",
    }
    assert validate_event(event) is True


def test_memory_payload_can_include_found_status() -> None:
    assert memory_payload("memory-1", MemoryType.LTM, found=True) == {
        "memory_id": "memory-1",
        "memory_type": "LTM",
        "found": True,
    }


def test_memory_events_list_contains_required_events() -> None:
    assert set(MEMORY_EVENTS) == {
        "MEMORY_STORE",
        "MEMORY_RETRIEVE",
        "MEMORY_UPDATE",
        "MEMORY_DELETE",
        "MEMORY_ARCHIVE",
        MEMORY_ARCHIVED,
        MEMORY_RESTORED,
        MEMORY_DECAY_APPLIED,
    }


def test_memory_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown memory event"):
        create_memory_event("MEMORY_UNKNOWN", payload={})
