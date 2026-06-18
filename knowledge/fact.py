"""Knowledge facts for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from knowledge.entity import current_timestamp

MIN_CONFIDENCE = 0.0
MAX_CONFIDENCE = 1.0
VALIDATION_PENDING = "pending"


@dataclass
class Fact:
    """A direct fact linking an entity to a target through a relationship."""

    id: str
    entity: str
    relation: str
    target: str
    confidence: float = 1.0
    source: str = "user"
    timestamp: str = field(default_factory=current_timestamp)
    validation_status: str = VALIDATION_PENDING

    @classmethod
    def create(
        cls,
        entity: str,
        relation: str,
        target: str,
        confidence: float = 1.0,
        source: str = "user",
        fact_id: str | None = None,
        validation_status: str = VALIDATION_PENDING,
    ) -> "Fact":
        """Create a fact with a generated ID when needed."""

        return cls(
            id=fact_id or str(uuid4()),
            entity=entity,
            relation=relation,
            target=target,
            confidence=confidence,
            source=source,
            timestamp=current_timestamp(),
            validation_status=validation_status,
        )

    def __post_init__(self) -> None:
        _validate_non_empty("Fact ID", self.id)
        _validate_non_empty("Fact entity", self.entity)
        _validate_non_empty("Fact relation", self.relation)
        _validate_non_empty("Fact target", self.target)
        _validate_non_empty("Fact source", self.source)
        _validate_non_empty("Fact timestamp", self.timestamp)
        _validate_non_empty("Fact validation_status", self.validation_status)

        if not isinstance(self.confidence, int | float):
            raise ValueError("Fact confidence must be a number.")

        if not MIN_CONFIDENCE <= float(self.confidence) <= MAX_CONFIDENCE:
            raise ValueError(
                f"Fact confidence must be between {MIN_CONFIDENCE} and {MAX_CONFIDENCE}."
            )

        self.confidence = float(self.confidence)

    def to_dict(self) -> dict[str, str | float]:
        """Return a dictionary representation of the fact."""

        return {
            "id": self.id,
            "entity": self.entity,
            "relation": self.relation,
            "target": self.target,
            "confidence": self.confidence,
            "source": self.source,
            "timestamp": self.timestamp,
            "validation_status": self.validation_status,
        }


def _validate_non_empty(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")
