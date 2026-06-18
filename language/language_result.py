"""Structured language result for Sigma Language Understanding Phase 6."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LanguageResult:
    """Structured result generated from human language."""

    intent: str
    entities: list[str] = field(default_factory=list)
    confidence: float = 0.0
    source_text: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.intent, str) or not self.intent.strip():
            raise ValueError("Language result intent must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Language result confidence must be between 0.0 and 1.0.")

        if not isinstance(self.source_text, str):
            raise ValueError("Language result source_text must be a string.")

    def to_dict(self) -> dict[str, str | float | list[str]]:
        """Return the required dictionary representation."""

        return {
            "intent": self.intent,
            "entities": self.entities,
            "confidence": self.confidence,
            "source_text": self.source_text,
        }
