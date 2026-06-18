"""Tests for the Sigma Phase 1 event bus."""

from __future__ import annotations

import pytest

from kernel.event_bus import Event, EventBus
from protocol import create_event


def test_event_bus_delivers_published_event_to_listener() -> None:
    received_events: list[Event] = []
    event_bus = EventBus()
    event = create_event(event="SYSTEM_START", source="Kernel")

    event_bus.register_listener("SYSTEM_START", received_events.append)
    event_bus.publish(event)

    assert received_events == [event]


def test_event_bus_unregisters_listener() -> None:
    received_events: list[Event] = []
    event_bus = EventBus()
    event = create_event(event="SYSTEM_START", source="Kernel")

    event_bus.register_listener("SYSTEM_START", received_events.append)
    event_bus.unregister_listener("SYSTEM_START", received_events.append)
    event_bus.publish(event)

    assert received_events == []


def test_event_bus_requires_event_name() -> None:
    event_bus = EventBus()

    with pytest.raises(ValueError, match="string 'event'"):
        event_bus.publish({"source": "Kernel", "data": {}})
