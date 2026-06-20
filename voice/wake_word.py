"""Wake-word detection for the Sigma Voice System."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class WakeWordResult:
    """Result of wake-word detection."""

    wake_word: str
    detected: bool
    remaining_text: str
    original_text: str

    def to_dict(self) -> dict[str, str | bool]:
        """Return a dictionary representation."""

        return {
            "wake_word": self.wake_word,
            "detected": self.detected,
            "remaining_text": self.remaining_text,
            "original_text": self.original_text,
        }


class WakeWord:
    """Simple prefix wake-word detector."""

    def __init__(self, wake_word: str = "Sigma") -> None:
        if not isinstance(wake_word, str) or not wake_word.strip():
            raise ValueError("Wake word must not be empty.")

        self.wake_word = wake_word.strip()
        self._pattern = re.compile(
            rf"^\s*{re.escape(self.wake_word)}\b[,:-]?\s*(.*)$",
            re.IGNORECASE,
        )

    def detect(self, text: str) -> WakeWordResult:
        """Detect the wake word and return remaining command text."""

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Wake-word input text must not be empty.")

        original_text = text.strip()
        match = self._pattern.match(original_text)
        if match is None:
            return WakeWordResult(
                wake_word=self.wake_word,
                detected=False,
                remaining_text=original_text,
                original_text=original_text,
            )

        return WakeWordResult(
            wake_word=self.wake_word,
            detected=True,
            remaining_text=match.group(1).strip(),
            original_text=original_text,
        )
