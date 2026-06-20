"""Voice session model for the Sigma Voice System."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

VOICE_SESSION_ACTIVE = "active"
VOICE_SESSION_ENDED = "ended"
VOICE_SESSION_ERROR = "error"
VOICE_SESSION_STATUSES: tuple[str, ...] = (
    VOICE_SESSION_ACTIVE,
    VOICE_SESSION_ENDED,
    VOICE_SESSION_ERROR,
)


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class VoiceSession:
    """State stored for an active or completed voice session."""

    session_id: str
    timestamp: str = field(default_factory=current_timestamp)
    input_audio_id: str = ""
    transcribed_text: str = ""
    response_text: str = ""
    duration: float = 0.0
    status: str = VOICE_SESSION_ACTIVE

    @classmethod
    def create(cls, session_id: str | None = None) -> "VoiceSession":
        """Create a new active voice session."""

        return cls(session_id=session_id or str(uuid4()))

    def record_audio(self, input_audio_id: str) -> None:
        """Store the current audio input identifier."""

        _validate_optional_text("Voice input_audio_id", input_audio_id)
        self.input_audio_id = input_audio_id

    def record_transcription(self, text: str) -> None:
        """Store the latest transcribed text."""

        _validate_required_text("Voice transcribed_text", text)
        self.transcribed_text = text

    def record_response(self, text: str, duration: float) -> None:
        """Store the latest Sigma response and processing duration."""

        _validate_required_text("Voice response_text", text)
        _validate_duration(duration)
        self.response_text = text
        self.duration = duration

    def end(self) -> None:
        """Mark the voice session as ended."""

        self.status = VOICE_SESSION_ENDED

    def fail(self, error: str, duration: float) -> None:
        """Mark the voice session as failed and store error text."""

        _validate_required_text("Voice error", error)
        _validate_duration(duration)
        self.response_text = error
        self.duration = duration
        self.status = VOICE_SESSION_ERROR

    def __post_init__(self) -> None:
        _validate_required_text("Voice session_id", self.session_id)
        _validate_required_text("Voice timestamp", self.timestamp)
        _validate_optional_text("Voice input_audio_id", self.input_audio_id)
        _validate_optional_text("Voice transcribed_text", self.transcribed_text)
        _validate_optional_text("Voice response_text", self.response_text)
        _validate_duration(self.duration)

        if self.status not in VOICE_SESSION_STATUSES:
            valid = ", ".join(VOICE_SESSION_STATUSES)
            raise ValueError(f"Voice session status must be one of: {valid}.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the voice session."""

        return {
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "input_audio_id": self.input_audio_id,
            "transcribed_text": self.transcribed_text,
            "response_text": self.response_text,
            "duration": self.duration,
            "status": self.status,
        }


def _validate_required_text(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")


def _validate_optional_text(field_name: str, value: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")


def _validate_duration(duration: float) -> None:
    if duration < 0:
        raise ValueError("Voice duration must not be negative.")
