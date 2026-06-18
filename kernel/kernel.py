"""Central Sigma Kernel for Phase 2."""

from __future__ import annotations

from typing import Any

from kernel.event_bus import Event, EventBus
from kernel.module_manager import ModuleManager
from protocol import DEFAULT_TARGET, ProtocolEvent, create_event, validate_event

SYSTEM_START = "SYSTEM_START"
SYSTEM_STOP = "SYSTEM_STOP"


class SigmaKernel:
    """Own the event bus and module manager for Sigma communication."""

    def __init__(
        self,
        event_bus: EventBus | None = None,
        module_manager: ModuleManager | None = None,
    ) -> None:
        self.event_bus = event_bus or EventBus()
        self.module_manager = module_manager or ModuleManager()
        self.is_running = False

    def register_module(self, name: str, module: Any | None = None) -> None:
        """Register a module and let it subscribe to events if supported."""

        self.module_manager.register_module(name, module)

        subscribe = getattr(module, "subscribe", None)
        if callable(subscribe):
            subscribe(self.event_bus)

    def unregister_module(self, name: str) -> None:
        """Unregister a module and let it detach from events if supported."""

        module = self.module_manager.get_module(name)
        unsubscribe = getattr(module, "unsubscribe", None)
        if callable(unsubscribe):
            unsubscribe(self.event_bus)

        self.module_manager.unregister_module(name)

    def list_modules(self) -> list[str]:
        """Return all registered module names."""

        return self.module_manager.list_modules()

    def get_module(self, name: str) -> Any | None:
        """Return a registered module by name."""

        return self.module_manager.get_module(name)

    def dispatch_event(
        self,
        event_name: str,
        source: str = "Kernel",
        target: str = DEFAULT_TARGET,
        payload: dict[str, Any] | None = None,
        version: str = "1.0",
    ) -> ProtocolEvent:
        """Create, validate, and publish a Sigma Protocol event."""

        event = create_event(
            event=event_name,
            source=source,
            target=target,
            payload=payload,
            version=version,
        )
        return self.publish_event(event)

    def publish_event(self, event: Event) -> ProtocolEvent:
        """Validate and publish an existing Sigma Protocol event."""

        validate_event(event)
        protocol_event = event  # type: ignore[assignment]
        self.event_bus.publish(protocol_event)
        return protocol_event

    def start(self) -> ProtocolEvent:
        """Start Sigma by publishing SYSTEM_START."""

        self.is_running = True
        return self.dispatch_event(SYSTEM_START)

    def stop(self) -> ProtocolEvent:
        """Stop Sigma by publishing SYSTEM_STOP."""

        event = self.dispatch_event(SYSTEM_STOP)
        self.is_running = False
        return event
