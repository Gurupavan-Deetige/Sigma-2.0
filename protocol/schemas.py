"""Schema constants and types for Sigma Protocol v1."""

from __future__ import annotations

from typing import Any, TypedDict

PROTOCOL_VERSION = "1.0"
SUPPORTED_PROTOCOL_VERSIONS: tuple[str, ...] = (PROTOCOL_VERSION,)
REQUIRED_EVENT_FIELDS: tuple[str, ...] = (
    "version",
    "event",
    "source",
    "target",
    "timestamp",
    "payload",
)


class ProtocolEvent(TypedDict):
    """Dictionary shape used by Sigma Protocol events."""

    version: str
    event: str
    source: str
    target: str
    timestamp: str
    payload: dict[str, Any]
