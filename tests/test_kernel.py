"""Tests for the Sigma Phase 1 kernel."""

from __future__ import annotations

import pytest

from kernel.demo_modules import LoggerModule, MonitorModule
from kernel.kernel import SYSTEM_START, SYSTEM_STOP, SigmaKernel
from protocol import DEFAULT_TARGET, PROTOCOL_VERSION, ProtocolValidationError


def test_kernel_start_dispatches_system_start_to_modules() -> None:
    messages: list[str] = []
    kernel = SigmaKernel()
    logger_module = LoggerModule(output=messages.append)
    monitor_module = MonitorModule(output=messages.append)

    kernel.register_module("LoggerModule", logger_module)
    kernel.register_module("MonitorModule", monitor_module)
    event = kernel.start()

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == SYSTEM_START
    assert event["source"] == "Kernel"
    assert event["target"] == DEFAULT_TARGET
    assert event["payload"] == {}
    assert event["timestamp"]
    assert kernel.is_running is True
    assert kernel.list_modules() == ["LoggerModule", "MonitorModule"]
    assert logger_module.received_events == [event]
    assert monitor_module.received_events == [event]
    assert messages == [
        "LoggerModule Received SYSTEM_START",
        "MonitorModule Received SYSTEM_START",
    ]


def test_kernel_stop_dispatches_system_stop() -> None:
    received_events: list[str] = []
    kernel = SigmaKernel()
    kernel.event_bus.register_listener(
        SYSTEM_STOP,
        lambda event: received_events.append(event["event"]),
    )

    kernel.start()
    event = kernel.stop()

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == SYSTEM_STOP
    assert event["source"] == "Kernel"
    assert event["target"] == DEFAULT_TARGET
    assert event["payload"] == {}
    assert kernel.is_running is False
    assert received_events == [SYSTEM_STOP]


def test_kernel_unregisters_module_subscriptions() -> None:
    messages: list[str] = []
    kernel = SigmaKernel()
    logger_module = LoggerModule(output=messages.append)

    kernel.register_module("LoggerModule", logger_module)
    kernel.unregister_module("LoggerModule")
    kernel.start()

    assert kernel.list_modules() == []
    assert messages == []


def test_kernel_rejects_invalid_protocol_events_before_publish() -> None:
    received_events: list[str] = []
    kernel = SigmaKernel()
    kernel.event_bus.register_listener(
        SYSTEM_START,
        lambda event: received_events.append(event["event"]),
    )

    with pytest.raises(ProtocolValidationError, match="missing required fields"):
        kernel.publish_event({"event": SYSTEM_START})

    assert received_events == []
