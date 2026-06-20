"""Planning manager for Sigma Planning System Phase 9."""

from __future__ import annotations

from typing import Any

from kernel.kernel import SigmaKernel
from planning.plan import Plan
from planning.plan_schema import (
    PLAN_STATUS_COMPLETED,
    PLAN_STATUS_FAILED,
    PlanSchema,
)
from planning.planner import Planner
from planning.planning_events import (
    PLAN_COMPLETED,
    PLAN_CREATED,
    PLAN_FAILED,
    PLAN_UPDATED,
    create_planning_event,
)
from protocol import ProtocolEvent


class PlanningManager:
    """Create, update, complete, and fail plans with protocol events."""

    def __init__(
        self,
        planner: Planner | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.planner = planner or Planner()
        self.kernel = kernel or SigmaKernel()
        self._plans: dict[str, Plan] = {}

    def create_plan(
        self,
        goal: str,
        intent: str = "CREATE_PLAN",
        resources: list[str] | None = None,
    ) -> Plan:
        """Create and store a plan."""

        plan = self.planner.create_plan(goal=goal, intent=intent, resources=resources)
        self._plans[plan.plan_id] = plan
        self._publish(PLAN_CREATED, self._plan_payload(plan))
        return plan

    def get_plan(self, plan_id: str) -> Plan | None:
        """Return a stored plan by ID."""

        return self._plans.get(plan_id)

    def list_plans(self) -> list[Plan]:
        """Return all stored plans."""

        return list(self._plans.values())

    def update_plan(self, plan_id: str, schema: PlanSchema) -> Plan:
        """Replace a plan schema."""

        plan = self._require_plan(plan_id)
        plan.schema = schema
        plan.touch()
        self._publish(PLAN_UPDATED, self._plan_payload(plan))
        return plan

    def complete_plan(self, plan_id: str) -> Plan:
        """Mark a plan as completed."""

        plan = self._require_plan(plan_id)
        plan.schema.status = PLAN_STATUS_COMPLETED
        plan.touch()
        self._publish(PLAN_COMPLETED, self._plan_payload(plan))
        return plan

    def fail_plan(self, plan_id: str, reason: str) -> Plan:
        """Mark a plan as failed."""

        if not reason.strip():
            raise ValueError("Plan failure reason must not be empty.")

        plan = self._require_plan(plan_id)
        plan.schema.status = PLAN_STATUS_FAILED
        plan.touch()
        payload = self._plan_payload(plan)
        payload["reason"] = reason
        self._publish(PLAN_FAILED, payload)
        return plan

    def _require_plan(self, plan_id: str) -> Plan:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise KeyError(f"Plan '{plan_id}' is not stored.")
        return plan

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_planning_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _plan_payload(plan: Plan) -> dict[str, Any]:
        return {
            "plan_id": plan.plan_id,
            "goal": plan.schema.goal,
            "status": plan.schema.status,
            "step_count": len(plan.schema.steps),
        }
