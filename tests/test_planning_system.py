"""Tests for Sigma Planning System."""

from __future__ import annotations

import pytest

from kernel import SigmaKernel
from planning import (
    PLAN_COMPLETED,
    PLAN_CREATED,
    PLAN_STATUS_ACTIVE,
    PLAN_STATUS_COMPLETED,
    PLANNING_EVENTS,
    Planner,
    PlanningManager,
    create_planning_event,
)
from protocol import PROTOCOL_VERSION, validate_event


def test_planner_creates_vlsi_interview_plan() -> None:
    plan = Planner().create_plan("Prepare for VLSI interview")

    assert plan.schema.status == PLAN_STATUS_ACTIVE
    assert [step.description for step in plan.schema.steps] == [
        "Review CMOS",
        "Review Verilog",
        "Practice questions",
        "Mock interview",
    ]


def test_planning_manager_publishes_lifecycle_events() -> None:
    kernel = SigmaKernel()
    manager = PlanningManager(kernel=kernel)
    received_events: list[dict] = []

    for event_name in (PLAN_CREATED, PLAN_COMPLETED):
        kernel.event_bus.register_listener(event_name, received_events.append)

    plan = manager.create_plan("Prepare for VLSI interview")
    completed = manager.complete_plan(plan.plan_id)

    assert completed.schema.status == PLAN_STATUS_COMPLETED
    assert [event["event"] for event in received_events] == [
        PLAN_CREATED,
        PLAN_COMPLETED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_planning_event_helper_is_protocol_compliant() -> None:
    event = create_planning_event(
        PLAN_CREATED,
        payload={"plan_id": "plan-1", "goal": "Study"},
    )

    assert validate_event(event) is True
    assert PLAN_CREATED in PLANNING_EVENTS


def test_planning_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown planning event"):
        create_planning_event("PLAN_UNKNOWN", payload={})
