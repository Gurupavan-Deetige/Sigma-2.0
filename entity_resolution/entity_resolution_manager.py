"""Manager for Sigma Entity Resolution Phase 8.5."""

from __future__ import annotations

from typing import Any

from entity_resolution.entity_buffer import EntityBuffer
from entity_resolution.entity_resolution_events import (
    ENTITY_NOT_FOUND,
    ENTITY_RESOLVE_REQUESTED,
    ENTITY_RESOLVED,
    create_entity_resolution_event,
)
from entity_resolution.entity_resolver import EntityResolutionResult, EntityResolver
from kernel.kernel import SigmaKernel
from protocol import ProtocolEvent


class EntityResolutionManager:
    """Publish entity resolution events around the reference resolver."""

    def __init__(
        self,
        resolver: EntityResolver | None = None,
        buffer: EntityBuffer | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.kernel = kernel or SigmaKernel()
        self.resolver = resolver or EntityResolver(buffer=buffer)

    def remember_entity(
        self,
        name: str,
        entity_type: str = "unknown",
        source: str = "manual",
        confidence: float = 1.0,
    ) -> None:
        """Remember an entity mention for future reference resolution."""

        self.resolver.remember_entity(
            name=name,
            entity_type=entity_type,
            source=source,
            confidence=confidence,
        )

    def resolve(
        self,
        reference: str,
        session_id: str | None = None,
    ) -> EntityResolutionResult:
        """Resolve a reference and publish protocol events."""

        self._publish(
            ENTITY_RESOLVE_REQUESTED,
            {
                "reference": reference,
                "session_id": session_id or "",
            },
        )
        result = self.resolver.resolve(reference, session_id=session_id)
        self._publish(ENTITY_RESOLVED if result.resolved else ENTITY_NOT_FOUND, result.to_dict())
        return result

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_entity_resolution_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)
