"""Sigma Protocol events for the Sigma Voice System."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

VOICE_SESSION_STARTED = "VOICE_SESSION_STARTED"
VOICE_AUDIO_RECEIVED = "VOICE_AUDIO_RECEIVED"
VOICE_TRANSCRIBED = "VOICE_TRANSCRIBED"
VOICE_REQUEST_SENT = "VOICE_REQUEST_SENT"
VOICE_RESPONSE_RECEIVED = "VOICE_RESPONSE_RECEIVED"
VOICE_SPOKEN = "VOICE_SPOKEN"
VOICE_SESSION_ENDED = "VOICE_SESSION_ENDED"
VOICE_ERROR = "VOICE_ERROR"

VOICE_EVENTS: tuple[str, ...] = (
    VOICE_SESSION_STARTED,
    VOICE_AUDIO_RECEIVED,
    VOICE_TRANSCRIBED,
    VOICE_REQUEST_SENT,
    VOICE_RESPONSE_RECEIVED,
    VOICE_SPOKEN,
    VOICE_SESSION_ENDED,
    VOICE_ERROR,
)


def create_voice_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "VoiceManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for voice processing."""

    if event_name not in VOICE_EVENTS:
        raise ValueError(f"Unknown voice event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
