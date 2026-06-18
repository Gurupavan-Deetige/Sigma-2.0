"""Tests for Sigma Language intent detection."""

from __future__ import annotations

from language import (
    LanguageIntent,
    confidence_for_intent,
    detect_intent,
    tokenize,
)


def test_detect_intent_store_memory_name_statement() -> None:
    assert detect_intent(tokenize("My name is Gurupavan")) == LanguageIntent.STORE_MEMORY


def test_detect_intent_retrieve_memory_question() -> None:
    assert detect_intent(tokenize("What is my name?")) == LanguageIntent.RETRIEVE_MEMORY


def test_detect_intent_store_knowledge_statement() -> None:
    assert detect_intent(tokenize("Dog is an Animal")) == LanguageIntent.STORE_KNOWLEDGE


def test_detect_intent_retrieve_knowledge_question() -> None:
    assert detect_intent(tokenize("What is Dog?")) == LanguageIntent.RETRIEVE_KNOWLEDGE


def test_detect_intent_reason_request() -> None:
    assert detect_intent(tokenize("Infer Dog")) == LanguageIntent.REASON


def test_detect_intent_unknown_for_unsupported_text() -> None:
    assert detect_intent(tokenize("hello there")) == LanguageIntent.UNKNOWN


def test_confidence_for_unknown_intent_is_zero() -> None:
    assert confidence_for_intent(LanguageIntent.UNKNOWN, []) == 0.0
