"""Voice processing results for the Sigma Voice System."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class VoiceResult:
    """Result returned after a voice turn."""

    transcription: str
    response: str
    provider: str
    confidence: float
    processing_time: float
    audio_output: str = ""
    success: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.transcription, str) or not self.transcription.strip():
            raise ValueError("Voice transcription must not be empty.")

        if not isinstance(self.response, str) or not self.response.strip():
            raise ValueError("Voice response must not be empty.")

        if not isinstance(self.provider, str) or not self.provider.strip():
            raise ValueError("Voice provider must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Voice confidence must be between 0.0 and 1.0.")

        if self.processing_time < 0:
            raise ValueError("Voice processing_time must not be negative.")

        if not isinstance(self.audio_output, str):
            raise ValueError("Voice audio_output must be a string.")

        if not isinstance(self.success, bool):
            raise ValueError("Voice success must be a boolean.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the voice result."""

        return {
            "transcription": self.transcription,
            "response": self.response,
            "provider": self.provider,
            "confidence": self.confidence,
            "processing_time": self.processing_time,
            "audio_output": self.audio_output,
            "success": self.success,
        }
