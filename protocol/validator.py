"""Validation helpers for Sigma Protocol events."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from protocol.schemas import (
    REQUIRED_EVENT_FIELDS,
    SUPPORTED_PROTOCOL_VERSIONS,
    ProtocolEvent,
)


class ProtocolValidationError(ValueError):
    """Raised when a Sigma Protocol event is invalid."""


def validate_event(event: dict[str, Any]) -> bool:
    """Validate a Sigma Protocol event dictionary.

    Returns True for valid events and raises ProtocolValidationError with a
    meaningful message for invalid events.
    """

    if not isinstance(event, dict):
        raise ProtocolValidationError("Protocol event must be a dictionary.")

    missing_fields = [field for field in REQUIRED_EVENT_FIELDS if field not in event]
    if missing_fields:
        missing = ", ".join(missing_fields)
        raise ProtocolValidationError(f"Protocol event missing required fields: {missing}")

    _validate_string_field(event, "version")
    _validate_string_field(event, "event")
    _validate_string_field(event, "source")
    _validate_string_field(event, "target")
    _validate_string_field(event, "timestamp")

    if event["version"] not in SUPPORTED_PROTOCOL_VERSIONS:
        supported = ", ".join(SUPPORTED_PROTOCOL_VERSIONS)
        raise ProtocolValidationError(
            f"Unsupported protocol version '{event['version']}'. Supported versions: {supported}"
        )

    if not isinstance(event["payload"], dict):
        raise ProtocolValidationError("Protocol event field 'payload' must be a dictionary.")

    _validate_iso8601_timestamp(event["timestamp"])

    return True


def as_protocol_event(event: dict[str, Any]) -> ProtocolEvent:
    """Validate and return an event typed as ProtocolEvent."""

    validate_event(event)
    return event  # type: ignore[return-value]


def _validate_string_field(event: dict[str, Any], field_name: str) -> None:
    value = event[field_name]
    if not isinstance(value, str) or not value.strip():
        raise ProtocolValidationError(
            f"Protocol event field '{field_name}' must be a non-empty string."
        )


def _validate_iso8601_timestamp(timestamp: str) -> None:
    normalized_timestamp = timestamp.replace("Z", "+00:00")
    try:
        datetime.fromisoformat(normalized_timestamp)
    except ValueError as exc:
        raise ProtocolValidationError(
            "Protocol event field 'timestamp' must be ISO8601 formatted."
        ) from exc
