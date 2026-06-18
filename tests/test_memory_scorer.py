"""Tests for Sigma Memory scoring."""

from __future__ import annotations

from memory import score_memory


def test_memory_scorer_gives_zero_for_empty_content() -> None:
    assert score_memory("") == 0


def test_memory_scorer_scores_important_keywords() -> None:
    score = score_memory("My important project goal is Sigma 2.0")

    assert score == 9


def test_memory_scorer_scores_name_keyword() -> None:
    assert score_memory("My name is Gurupavan") == 3


def test_memory_scorer_caps_score_at_maximum() -> None:
    content = "important project goal name " * 10

    assert score_memory(content) == 10
