"""Provider interfaces for the Sigma Voice System."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class SpeechToTextProvider(ABC):
    """Base interface for pluggable speech-to-text providers."""

    provider_name = "base-stt"
    confidence = 1.0

    @abstractmethod
    def transcribe(self, audio: Any) -> str:
        """Convert audio input into text."""


class TextToSpeechProvider(ABC):
    """Base interface for pluggable text-to-speech providers."""

    provider_name = "base-tts"

    @abstractmethod
    def speak(self, text: str) -> str:
        """Convert response text into a voice output identifier."""


def audio_to_text(audio: Any) -> str:
    """Extract mock text from common local test audio shapes."""

    if isinstance(audio, str):
        return audio.strip()

    if isinstance(audio, bytes):
        return audio.decode("utf-8").strip()

    if isinstance(audio, dict):
        for key in ("text", "transcription", "audio", "content"):
            value = audio.get(key)
            if isinstance(value, str | bytes):
                return audio_to_text(value)

    raise ValueError("Audio input did not contain transcribable text.")
