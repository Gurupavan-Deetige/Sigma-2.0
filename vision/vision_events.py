"""Sigma Protocol events for the Sigma Vision System."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

VISION_SESSION_STARTED = "VISION_SESSION_STARTED"
VISION_IMAGE_RECEIVED = "VISION_IMAGE_RECEIVED"
VISION_SCREEN_CAPTURED = "VISION_SCREEN_CAPTURED"
VISION_TEXT_EXTRACTED = "VISION_TEXT_EXTRACTED"
VISION_OBJECTS_DETECTED = "VISION_OBJECTS_DETECTED"
VISION_CONTEXT_CREATED = "VISION_CONTEXT_CREATED"
VISION_SESSION_COMPLETED = "VISION_SESSION_COMPLETED"
VISION_ERROR = "VISION_ERROR"

VISION_EVENTS: tuple[str, ...] = (
    VISION_SESSION_STARTED,
    VISION_IMAGE_RECEIVED,
    VISION_SCREEN_CAPTURED,
    VISION_TEXT_EXTRACTED,
    VISION_OBJECTS_DETECTED,
    VISION_CONTEXT_CREATED,
    VISION_SESSION_COMPLETED,
    VISION_ERROR,
)


def create_vision_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "VisionManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for vision processing."""

    if event_name not in VISION_EVENTS:
        raise ValueError(f"Unknown vision event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
