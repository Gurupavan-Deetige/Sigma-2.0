"""Tests for Sigma Protocol Phase 2."""

from __future__ import annotations

import pytest

from protocol import (
    PROTOCOL_VERSION,
    ProtocolValidationError,
    create_event,
    is_supported_version,
    validate_event,
)


def test_create_event_builds_protocol_compliant_event() -> None:
    event = create_event(
        event="SYSTEM_START",
        source="Kernel",
        target="LoggerModule",
        payload={"status": "starting"},
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == "SYSTEM_START"
    assert event["source"] == "Kernel"
    assert event["target"] == "LoggerModule"
    assert event["payload"] == {"status": "starting"}
    assert validate_event(event) is True


def test_validate_event_rejects_missing_required_fields() -> None:
    with pytest.raises(ProtocolValidationError, match="missing required fields"):
        validate_event({"event": "SYSTEM_START"})


def test_validate_event_rejects_invalid_types() -> None:
    event = create_event(event="SYSTEM_START", source="Kernel")
    event["payload"] = "invalid"

    with pytest.raises(ProtocolValidationError, match="payload"):
        validate_event(event)


def test_validate_event_rejects_unsupported_version() -> None:
    event = create_event(event="SYSTEM_START", source="Kernel")
    event["version"] = "2.0"

    with pytest.raises(ProtocolValidationError, match="Unsupported protocol version"):
        validate_event(event)


def test_protocol_version_support() -> None:
    assert is_supported_version("1.0") is True
    assert is_supported_version("2.0") is False
