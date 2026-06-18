"""Knowledge entities for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class Entity:
    """A knowledge graph node."""

    id: str
    name: str
    type: str = "concept"
    created_at: str = field(default_factory=current_timestamp)

    @classmethod
    def create(
        cls,
        name: str,
        entity_type: str = "concept",
        entity_id: str | None = None,
    ) -> "Entity":
        """Create an entity with a generated ID when needed."""

        return cls(
            id=entity_id or str(uuid4()),
            name=name,
            type=entity_type,
            created_at=current_timestamp(),
        )

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Entity ID must not be empty.")

        if not self.name.strip():
            raise ValueError("Entity name must not be empty.")

        if not self.type.strip():
            raise ValueError("Entity type must not be empty.")

        if not self.created_at.strip():
            raise ValueError("Entity created_at must not be empty.")

    def to_dict(self) -> dict[str, str]:
        """Return a dictionary representation of the entity."""

        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "created_at": self.created_at,
        }
