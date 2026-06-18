"""Demo modules used to prove Phase 1 kernel event delivery."""

from __future__ import annotations

from collections.abc import Callable

from kernel.event_bus import Event, EventBus
from kernel.kernel import SYSTEM_START

OutputFunction = Callable[[str], None]


class LoggerModule:
    """Demo module that reacts to SYSTEM_START."""

    def __init__(self, output: OutputFunction = print) -> None:
        self._output = output
        self.received_events: list[Event] = []

    def subscribe(self, event_bus: EventBus) -> None:
        """Subscribe this module to startup events."""

        event_bus.register_listener(SYSTEM_START, self.handle_system_start)

    def unsubscribe(self, event_bus: EventBus) -> None:
        """Detach this module from startup events."""

        event_bus.unregister_listener(SYSTEM_START, self.handle_system_start)

    def handle_system_start(self, event: Event) -> None:
        """Handle the Phase 1 SYSTEM_START event."""

        self.received_events.append(event)
        self._output("LoggerModule Received SYSTEM_START")


class MonitorModule:
    """Demo module that reacts to SYSTEM_START."""

    def __init__(self, output: OutputFunction = print) -> None:
        self._output = output
        self.received_events: list[Event] = []

    def subscribe(self, event_bus: EventBus) -> None:
        """Subscribe this module to startup events."""

        event_bus.register_listener(SYSTEM_START, self.handle_system_start)

    def unsubscribe(self, event_bus: EventBus) -> None:
        """Detach this module from startup events."""

        event_bus.unregister_listener(SYSTEM_START, self.handle_system_start)

    def handle_system_start(self, event: Event) -> None:
        """Handle the Phase 1 SYSTEM_START event."""

        self.received_events.append(event)
        self._output("MonitorModule Received SYSTEM_START")
