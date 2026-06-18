"""Tests for Sigma Language tokenization."""

from __future__ import annotations

import pytest

from language import normalize_text, tokenize


def test_normalize_text_lowercases_and_removes_extra_spaces() -> None:
    assert normalize_text("  My   name is   Gurupavan  ") == "my name is gurupavan"


def test_tokenize_splits_normalized_text() -> None:
    tokens = tokenize("My name is Gurupavan")

    assert tokens == ["my", "name", "is", "gurupavan"]


def test_tokenize_removes_simple_punctuation() -> None:
    tokens = tokenize("What is my name?")

    assert tokens == ["what", "is", "my", "name"]


def test_tokenizer_rejects_non_string_text() -> None:
    with pytest.raises(ValueError, match="string"):
        tokenize(123)  # type: ignore[arg-type]
