"""Tests for Sigma Language parser."""

from __future__ import annotations

import pytest

from language import (
    RETRIEVE_MEMORY,
    STORE_KNOWLEDGE,
    STORE_MEMORY,
    UNKNOWN,
    LanguageParser,
    LanguageResult,
    parse_text,
)


def test_parser_converts_name_statement_to_store_memory_result() -> None:
    result = parse_text("My name is Gurupavan")

    assert result.to_dict() == {
        "intent": STORE_MEMORY,
        "entities": ["Gurupavan"],
        "confidence": 1.0,
        "source_text": "My name is Gurupavan",
    }


def test_parser_converts_knowledge_statement_to_store_knowledge_result() -> None:
    parser = LanguageParser()

    result = parser.parse("Dog is an Animal")

    assert result.intent == STORE_KNOWLEDGE
    assert result.entities == ["Dog", "Animal"]
    assert result.confidence == 1.0


def test_parser_converts_memory_question_to_retrieve_memory_result() -> None:
    result = parse_text("What is my name?")

    assert result.intent == RETRIEVE_MEMORY
    assert result.entities == []
    assert result.confidence == 1.0


def test_parser_returns_unknown_for_unsupported_text() -> None:
    result = parse_text("hello there")

    assert result.intent == UNKNOWN
    assert result.entities == []
    assert result.confidence == 0.0


def test_language_result_rejects_invalid_confidence() -> None:
    with pytest.raises(ValueError, match="confidence"):
        LanguageResult(intent=STORE_MEMORY, confidence=1.5, source_text="bad")
