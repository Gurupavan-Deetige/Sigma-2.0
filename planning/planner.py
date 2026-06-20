"""Offline deterministic planner for Sigma Planning System Phase 9."""

from __future__ import annotations

from planning.plan import Plan
from planning.plan_schema import PLAN_STATUS_ACTIVE, PlanSchema
from planning.plan_step import PlanStep


class Planner:
    """Convert goals into structured plans without external services."""

    def create_plan(
        self,
        goal: str,
        intent: str = "CREATE_PLAN",
        resources: list[str] | None = None,
    ) -> Plan:
        """Create a plan for a goal."""

        normalized_goal = goal.strip().lower()
        step_descriptions = self._step_descriptions(normalized_goal)
        steps = [
            PlanStep(
                description=description,
                expected_outcome=f"Completed: {description}",
            )
            for description in step_descriptions
        ]
        schema = PlanSchema(
            intent=intent,
            goal=goal,
            steps=steps,
            resources=resources or [],
            preconditions=["Goal is clear"],
            expected_outcomes=[f"Goal achieved: {goal}"],
            fallback="Review the goal and rebuild the plan with smaller steps.",
            status=PLAN_STATUS_ACTIVE,
        )
        return Plan(schema=schema)

    @staticmethod
    def _step_descriptions(normalized_goal: str) -> list[str]:
        if "vlsi" in normalized_goal and "interview" in normalized_goal:
            return [
                "Review CMOS",
                "Review Verilog",
                "Practice questions",
                "Mock interview",
            ]

        return [
            "Clarify the goal",
            "Identify required resources",
            "Complete the next concrete task",
            "Review the outcome",
        ]
