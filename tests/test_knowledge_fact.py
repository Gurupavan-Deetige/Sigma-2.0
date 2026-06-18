"""Tests for Sigma Knowledge facts."""

from __future__ import annotations

import pytest

from knowledge import Fact, VALIDATION_PENDING


def test_fact_create_builds_direct_fact() -> None:
    fact = Fact.create(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        source="user",
        fact_id="fact-dog-animal",
    )

    assert fact.id == "fact-dog-animal"
    assert fact.entity == "Dog"
    assert fact.relation == "IS_A"
    assert fact.target == "Animal"
    assert fact.confidence == 0.95
    assert fact.source == "user"
    assert fact.validation_status == VALIDATION_PENDING
    assert fact.to_dict()["entity"] == "Dog"


def test_fact_rejects_invalid_confidence() -> None:
    with pytest.raises(ValueError, match="confidence"):
        Fact.create("Dog", "IS_A", "Animal", confidence=1.5)


def test_fact_rejects_empty_target() -> None:
    with pytest.raises(ValueError, match="target"):
        Fact.create("Dog", "IS_A", "")
