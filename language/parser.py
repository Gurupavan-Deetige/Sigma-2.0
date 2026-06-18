"""Rule-based parser for Sigma Language Understanding Phase 6."""

from __future__ import annotations

from language.entity import extract_entities
from language.intent import confidence_for_intent, detect_intent
from language.language_result import LanguageResult
from language.tokenizer import tokenize


class LanguageParser:
    """Convert user text into a structured language result."""

    def parse(self, source_text: str) -> LanguageResult:
        """Parse human language into intent, entities, confidence, and source."""

        tokens = tokenize(source_text)
        intent = detect_intent(tokens)
        entities = extract_entities(source_text, intent)
        confidence = confidence_for_intent(intent, entities)

        return LanguageResult(
            intent=intent.value,
            entities=entities,
            confidence=confidence,
            source_text=source_text,
        )


def parse_text(source_text: str) -> LanguageResult:
    """Parse text using the default parser."""

    return LanguageParser().parse(source_text)
