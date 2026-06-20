"""Learning result model for Sigma Learning System Phase 16."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

LEARNING_STATUS_ACTIVE = "active"
LEARNING_STATUS_ARCHIVED = "archived"
LEARNING_STATUSES: tuple[str, ...] = (
    LEARNING_STATUS_ACTIVE,
    LEARNING_STATUS_ARCHIVED,
)


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class LearningResult:
    """A learned pattern, preference, habit, workflow, or feedback signal."""

    pattern: str
    confidence: float
    frequency: int
    source: str
    timestamp: str = field(default_factory=current_timestamp)
    status: str = LEARNING_STATUS_ACTIVE
    result_id: str = field(default_factory=lambda: str(uuid4()))
    data: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_text("Learning result pattern", self.pattern)
        _validate_text("Learning result source", self.source)
        _validate_text("Learning result timestamp", self.timestamp)
        _validate_text("Learning result id", self.result_id)

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Learning confidence must be between 0.0 and 1.0.")

        if self.frequency <= 0:
            raise ValueError("Learning frequency must be positive.")

        if self.status not in LEARNING_STATUSES:
            valid = ", ".join(LEARNING_STATUSES)
            raise ValueError(f"Learning status must be one of: {valid}.")

        if not isinstance(self.data, dict):
            raise ValueError("Learning result data must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the learning result."""

        return {
            "result_id": self.result_id,
            "pattern": self.pattern,
            "confidence": self.confidence,
            "frequency": self.frequency,
            "source": self.source,
            "timestamp": self.timestamp,
            "status": self.status,
            "data": self.data,
        }


def _validate_text(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")
