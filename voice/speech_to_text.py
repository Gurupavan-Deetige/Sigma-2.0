"""Speech-to-text adapters for the Sigma Voice System."""

from __future__ import annotations

from typing import Any

from voice.provider_base import SpeechToTextProvider, audio_to_text


class MockSpeechToTextProvider(SpeechToTextProvider):
    """Dependency-free offline mock STT provider.

    The mock treats text or UTF-8 bytes as already-captured audio content. This
    keeps Phase 14 testable while leaving the provider boundary ready for Vosk
    or local Whisper later.
    """

    provider_name = "mock-stt"

    def __init__(
        self,
        transcriptions: dict[str, str] | None = None,
        confidence: float = 1.0,
    ) -> None:
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("STT confidence must be between 0.0 and 1.0.")

        self.transcriptions = transcriptions or {}
        self.confidence = confidence

    def transcribe(self, audio: Any) -> str:
        """Return mapped or directly extracted text from mock audio input."""

        text = audio_to_text(audio)
        transcription = self.transcriptions.get(text, text).strip()
        if not transcription:
            raise ValueError("STT provider returned empty transcription.")

        return transcription


class SpeechToText:
    """Facade used by VoiceManager for speech transcription."""

    def __init__(self, provider: SpeechToTextProvider | None = None) -> None:
        self.provider = provider or MockSpeechToTextProvider()

    @property
    def provider_name(self) -> str:
        """Return the active provider name."""

        return self.provider.provider_name

    @property
    def confidence(self) -> float:
        """Return the provider confidence for the last transcription."""

        return float(getattr(self.provider, "confidence", 1.0))

    def transcribe(self, audio: Any) -> str:
        """Convert audio input into non-empty text."""

        text = self.provider.transcribe(audio).strip()
        if not text:
            raise ValueError("Speech transcription must not be empty.")

        return text
