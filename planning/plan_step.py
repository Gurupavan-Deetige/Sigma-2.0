"""Plan step model for Sigma Planning System Phase 9."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

PLAN_STEP_PENDING = "pending"
PLAN_STEP_COMPLETED = "completed"
PLAN_STEP_FAILED = "failed"
VALID_PLAN_STEP_STATUSES: tuple[str, ...] = (
    PLAN_STEP_PENDING,
    PLAN_STEP_COMPLETED,
    PLAN_STEP_FAILED,
)


@dataclass
class PlanStep:
    """A single step inside an executable Sigma plan."""

    description: str
    step_id: str = field(default_factory=lambda: str(uuid4()))
    status: str = PLAN_STEP_PENDING
    resources: list[str] = field(default_factory=list)
    preconditions: list[str] = field(default_factory=list)
    expected_outcome: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.step_id, str) or not self.step_id.strip():
            raise ValueError("Plan step ID must not be empty.")

        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("Plan step description must not be empty.")

        if self.status not in VALID_PLAN_STEP_STATUSES:
            valid = ", ".join(VALID_PLAN_STEP_STATUSES)
            raise ValueError(f"Plan step status must be one of: {valid}.")

        if not isinstance(self.resources, list):
            raise ValueError("Plan step resources must be a list.")

        if not isinstance(self.preconditions, list):
            raise ValueError("Plan step preconditions must be a list.")

        if not isinstance(self.expected_outcome, str):
            raise ValueError("Plan step expected_outcome must be a string.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the step."""

        return {
            "step_id": self.step_id,
            "description": self.description,
            "status": self.status,
            "resources": self.resources,
            "preconditions": self.preconditions,
            "expected_outcome": self.expected_outcome,
        }
