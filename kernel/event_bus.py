"""Simple event bus for Sigma 2.0 Phase 1."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

Event = dict[str, Any]
EventListener = Callable[[Event], None]


class EventBus:
    """Register listeners and deliver published events to them."""

    def __init__(self) -> None:
        self._listeners: dict[str, list[EventListener]] = {}

    def register_listener(self, event_name: str, listener: EventListener) -> None:
        """Register a listener for an event name."""

        self._validate_event_name(event_name)
        listeners = self._listeners.setdefault(event_name, [])

        if listener not in listeners:
            listeners.append(listener)

    def unregister_listener(self, event_name: str, listener: EventListener) -> None:
        """Remove a listener from an event name."""

        self._validate_event_name(event_name)
        listeners = self._listeners.get(event_name)

        if not listeners:
            return

        if listener in listeners:
            listeners.remove(listener)

        if not listeners:
            del self._listeners[event_name]

    def publish(self, event: Event) -> None:
        """Publish an event dictionary to registered listeners."""

        event_name = event.get("event")
        if not isinstance(event_name, str):
            raise ValueError("Event dictionary must include a string 'event' value.")

        for listener in list(self._listeners.get(event_name, [])):
            listener(event)

    @staticmethod
    def _validate_event_name(event_name: str) -> None:
        if not event_name:
            raise ValueError("Event name must not be empty.")
