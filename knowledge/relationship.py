"""Knowledge relationships for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4


@dataclass
class Relationship:
    """A direct relationship type between knowledge entities."""

    id: str
    name: str
    description: str = ""

    @classmethod
    def create(
        cls,
        name: str,
        description: str = "",
        relationship_id: str | None = None,
    ) -> "Relationship":
        """Create a relationship with a generated ID when needed."""

        return cls(
            id=relationship_id or str(uuid4()),
            name=name,
            description=description,
        )

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Relationship ID must not be empty.")

        if not self.name.strip():
            raise ValueError("Relationship name must not be empty.")

    def to_dict(self) -> dict[str, str]:
        """Return a dictionary representation of the relationship."""

        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }
