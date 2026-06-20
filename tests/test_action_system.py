"""Tests for Sigma Action System."""

from __future__ import annotations

import pytest

from actions import (
    ACTION_BLOCKED,
    ACTION_EXECUTED,
    ACTION_REQUESTED,
    ACTION_STATUS_BLOCKED,
    ACTION_STATUS_EXECUTED,
    ACTION_VALIDATED,
    CREATE_FOLDER,
    OPEN_FILE,
    RUN_SCRIPT,
    ActionManager,
    create_action_event,
)
from kernel import SigmaKernel
from protocol import PROTOCOL_VERSION, validate_event


def test_action_manager_executes_safe_open_action_as_simulation() -> None:
    kernel = SigmaKernel()
    manager = ActionManager(kernel=kernel)
    received_events: list[dict] = []

    for event_name in (ACTION_REQUESTED, ACTION_VALIDATED, ACTION_EXECUTED):
        kernel.event_bus.register_listener(event_name, received_events.append)

    result = manager.request_action(OPEN_FILE, "notes.txt")

    assert result.status == ACTION_STATUS_EXECUTED
    assert result.message == "Simulated execution for OPEN_FILE: notes.txt"
    assert [event["event"] for event in received_events] == [
        ACTION_REQUESTED,
        ACTION_VALIDATED,
        ACTION_EXECUTED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_action_manager_blocks_file_modification_without_confirmation() -> None:
    manager = ActionManager()

    result = manager.request_action(CREATE_FOLDER, "new-folder")

    assert result.status == ACTION_STATUS_BLOCKED
    assert "requires confirmation" in result.message


def test_action_manager_blocks_terminal_action_without_approval() -> None:
    kernel = SigmaKernel()
    manager = ActionManager(kernel=kernel)
    received_events: list[str] = []
    kernel.event_bus.register_listener(
        ACTION_BLOCKED,
        lambda event: received_events.append(event["event"]),
    )

    result = manager.request_action(RUN_SCRIPT, "build.ps1", confirmed=True)

    assert result.status == ACTION_STATUS_BLOCKED
    assert "requires explicit approval" in result.message
    assert received_events == [ACTION_BLOCKED]


def test_action_event_helper_is_protocol_compliant() -> None:
    event = create_action_event(ACTION_REQUESTED, payload={"action_id": "action-1"})

    assert validate_event(event) is True


def test_action_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown action event"):
        create_action_event("ACTION_UNKNOWN", payload={})
