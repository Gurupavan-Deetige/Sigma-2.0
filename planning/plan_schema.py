"""Plan schema for Sigma Planning System Phase 9."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from planning.plan_step import PlanStep

PLAN_STATUS_DRAFT = "draft"
PLAN_STATUS_ACTIVE = "active"
PLAN_STATUS_COMPLETED = "completed"
PLAN_STATUS_FAILED = "failed"
VALID_PLAN_STATUSES: tuple[str, ...] = (
    PLAN_STATUS_DRAFT,
    PLAN_STATUS_ACTIVE,
    PLAN_STATUS_COMPLETED,
    PLAN_STATUS_FAILED,
)


@dataclass
class PlanSchema:
    """Structured plan schema required by Sigma Phase 9."""

    intent: str
    goal: str
    steps: list[PlanStep]
    resources: list[str] = field(default_factory=list)
    preconditions: list[str] = field(default_factory=list)
    expected_outcomes: list[str] = field(default_factory=list)
    fallback: str = ""
    status: str = PLAN_STATUS_DRAFT

    def __post_init__(self) -> None:
        if not isinstance(self.intent, str) or not self.intent.strip():
            raise ValueError("Plan intent must not be empty.")

        if not isinstance(self.goal, str) or not self.goal.strip():
            raise ValueError("Plan goal must not be empty.")

        if not self.steps:
            raise ValueError("Plan must contain at least one step.")

        if not all(isinstance(step, PlanStep) for step in self.steps):
            raise ValueError("Plan steps must be PlanStep instances.")

        for field_name in ("resources", "preconditions", "expected_outcomes"):
            value = getattr(self, field_name)
            if not isinstance(value, list):
                raise ValueError(f"Plan {field_name} must be a list.")

        if not isinstance(self.fallback, str):
            raise ValueError("Plan fallback must be a string.")

        if self.status not in VALID_PLAN_STATUSES:
            valid = ", ".join(VALID_PLAN_STATUSES)
            raise ValueError(f"Plan status must be one of: {valid}.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the schema."""

        return {
            "intent": self.intent,
            "goal": self.goal,
            "steps": [step.to_dict() for step in self.steps],
            "resources": self.resources,
            "preconditions": self.preconditions,
            "expected_outcomes": self.expected_outcomes,
            "fallback": self.fallback,
            "status": self.status,
        }
