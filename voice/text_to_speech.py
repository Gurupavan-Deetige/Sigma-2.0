"""Text-to-speech adapters for the Sigma Voice System."""

from __future__ import annotations

from hashlib import sha1

from voice.provider_base import TextToSpeechProvider


class MockTextToSpeechProvider(TextToSpeechProvider):
    """Dependency-free offline mock TTS provider."""

    provider_name = "mock-tts"

    def __init__(self) -> None:
        self.spoken_texts: list[str] = []

    def speak(self, text: str) -> str:
        """Record spoken text and return a stable mock audio identifier."""

        clean_text = _validate_text(text)
        self.spoken_texts.append(clean_text)
        digest = sha1(clean_text.encode("utf-8")).hexdigest()[:12]
        return f"mock-audio://{digest}"


class TextToSpeech:
    """Facade used by VoiceManager for speech synthesis."""

    def __init__(self, provider: TextToSpeechProvider | None = None) -> None:
        self.provider = provider or MockTextToSpeechProvider()

    @property
    def provider_name(self) -> str:
        """Return the active provider name."""

        return self.provider.provider_name

    def speak(self, text: str) -> str:
        """Convert non-empty text into a voice output identifier."""

        return self.provider.speak(text)


def _validate_text(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("TTS text must not be empty.")

    return text.strip()
