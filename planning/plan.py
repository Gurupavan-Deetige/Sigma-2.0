"""Plan model for Sigma Planning System Phase 9."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from planning.plan_schema import PlanSchema


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class Plan:
    """A persisted in-memory Sigma plan with schema and timestamps."""

    schema: PlanSchema
    plan_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=current_timestamp)
    updated_at: str = field(default_factory=current_timestamp)

    def __post_init__(self) -> None:
        if not isinstance(self.plan_id, str) or not self.plan_id.strip():
            raise ValueError("Plan ID must not be empty.")

        if not isinstance(self.schema, PlanSchema):
            raise ValueError("Plan schema must be a PlanSchema instance.")

        if not isinstance(self.created_at, str) or not self.created_at.strip():
            raise ValueError("Plan created_at must not be empty.")

        if not isinstance(self.updated_at, str) or not self.updated_at.strip():
            raise ValueError("Plan updated_at must not be empty.")

    def touch(self) -> None:
        """Update the plan modified timestamp."""

        self.updated_at = current_timestamp()

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the plan."""

        return {
            "plan_id": self.plan_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "schema": self.schema.to_dict(),
        }
