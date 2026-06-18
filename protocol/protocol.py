"""Event creation helpers for Sigma Protocol v1."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from protocol.schemas import PROTOCOL_VERSION, ProtocolEvent
from protocol.validator import as_protocol_event

DEFAULT_TARGET = "Broadcast"


def create_event(
    event: str,
    source: str,
    target: str = DEFAULT_TARGET,
    payload: dict[str, Any] | None = None,
    version: str = PROTOCOL_VERSION,
    timestamp: str | None = None,
) -> ProtocolEvent:
    """Create and validate a Sigma Protocol event."""

    protocol_event: dict[str, Any] = {
        "version": version,
        "event": event,
        "source": source,
        "target": target,
        "timestamp": timestamp or _current_timestamp(),
        "payload": payload or {},
    }

    return as_protocol_event(protocol_event)


def is_supported_version(version: str) -> bool:
    """Return whether a protocol version is supported."""

    return version == PROTOCOL_VERSION


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()
