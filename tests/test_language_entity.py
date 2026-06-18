"""Tests for Sigma Language entity extraction."""

from __future__ import annotations

import pytest

from language import LanguageIntent, extract_entities


def test_extract_entities_from_name_statement() -> None:
    entities = extract_entities("My name is Gurupavan", LanguageIntent.STORE_MEMORY)

    assert entities == ["Gurupavan"]


def test_extract_entities_from_knowledge_statement() -> None:
    entities = extract_entities("Dog is an Animal", LanguageIntent.STORE_KNOWLEDGE)

    assert entities == ["Dog", "Animal"]


def test_extract_entities_from_knowledge_question() -> None:
    entities = extract_entities("What is Dog?", LanguageIntent.RETRIEVE_KNOWLEDGE)

    assert entities == ["Dog"]


def test_extract_entities_from_reason_request() -> None:
    entities = extract_entities("Reason about Dog", LanguageIntent.REASON)

    assert entities == ["Dog"]


def test_extract_entities_returns_empty_for_memory_retrieval() -> None:
    entities = extract_entities("What is my name?", LanguageIntent.RETRIEVE_MEMORY)

    assert entities == []


def test_extract_entities_rejects_non_string_source() -> None:
    with pytest.raises(ValueError, match="Source text"):
        extract_entities(123, LanguageIntent.UNKNOWN)  # type: ignore[arg-type]
