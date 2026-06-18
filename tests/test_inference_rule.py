"""Tests for Sigma Reasoning inference rules."""

from __future__ import annotations

import pytest

from knowledge import Fact
from reasoning import (
    IS_A_TRANSITIVE_RULE,
    REASONING_TRANSITIVE,
    calculate_transitive_confidence,
    fact_statement,
)


def test_is_a_transitive_rule_applies_to_chain() -> None:
    first = Fact.create("Dog", "IS_A", "Animal", confidence=0.95)
    second = Fact.create("Animal", "IS_A", "LivingThing", confidence=0.95)

    result = IS_A_TRANSITIVE_RULE.apply(first, second)

    assert result.source_fact_1 == "Dog IS_A Animal"
    assert result.source_fact_2 == "Animal IS_A LivingThing"
    assert result.conclusion == "Dog IS_A LivingThing"
    assert result.confidence == 0.9
    assert result.reasoning_type == REASONING_TRANSITIVE
    assert result.inferred is True


def test_is_a_transitive_rule_rejects_unrelated_facts() -> None:
    first = Fact.create("Dog", "IS_A", "Animal")
    second = Fact.create("Apple", "IS_A", "Fruit")

    with pytest.raises(ValueError, match="do not satisfy"):
        IS_A_TRANSITIVE_RULE.apply(first, second)


def test_fact_statement_formats_fact() -> None:
    fact = Fact.create("Apple", "IS_A", "Fruit")

    assert fact_statement(fact) == "Apple IS_A Fruit"


def test_transitive_confidence_uses_lower_source_confidence() -> None:
    first = Fact.create("Dog", "IS_A", "Animal", confidence=0.8)
    second = Fact.create("Animal", "IS_A", "LivingThing", confidence=0.95)

    assert calculate_transitive_confidence(first, second) == 0.76
