"""Recent entity buffer for Sigma Entity Resolution Phase 8.5."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class BufferedEntity:
    """A recently mentioned entity available for reference resolution."""

    name: str
    entity_type: str = "unknown"
    source: str = "unknown"
    confidence: float = 1.0
    timestamp: str = field(default_factory=current_timestamp)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Buffered entity name must not be empty.")

        if not isinstance(self.entity_type, str) or not self.entity_type.strip():
            raise ValueError("Buffered entity type must not be empty.")

        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Buffered entity source must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Buffered entity confidence must be between 0.0 and 1.0.")

        if not isinstance(self.metadata, dict):
            raise ValueError("Buffered entity metadata must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the buffered entity."""

        return {
            "name": self.name,
            "entity_type": self.entity_type,
            "source": self.source,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


class EntityBuffer:
    """Bounded in-memory buffer of recently mentioned entities."""

    def __init__(self, capacity: int = 20) -> None:
        if capacity <= 0:
            raise ValueError("Entity buffer capacity must be positive.")

        self.capacity = capacity
        self._entities: list[BufferedEntity] = []

    def add_entity(
        self,
        name: str,
        entity_type: str = "unknown",
        source: str = "unknown",
        confidence: float = 1.0,
        metadata: dict[str, Any] | None = None,
    ) -> BufferedEntity:
        """Add an entity to the recent buffer."""

        entity = BufferedEntity(
            name=name,
            entity_type=entity_type,
            source=source,
            confidence=confidence,
            metadata=metadata or {},
        )
        self._entities.append(entity)

        if len(self._entities) > self.capacity:
            self._entities = self._entities[-self.capacity :]

        return entity

    def recent_entities(self) -> list[BufferedEntity]:
        """Return buffered entities in insertion order."""

        return list(self._entities)

    def latest(self, entity_type: str | None = None) -> BufferedEntity | None:
        """Return the latest buffered entity, optionally filtered by type."""

        for entity in reversed(self._entities):
            if entity_type is None or entity.entity_type == entity_type:
                return entity

        return None

    def clear(self) -> None:
        """Clear all buffered entities."""

        self._entities.clear()
