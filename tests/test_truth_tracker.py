"""Tests for Sigma Knowledge truth tracking."""

from __future__ import annotations

from knowledge import (
    VALIDATION_ACCEPTED,
    VALIDATION_CONFLICT,
    Fact,
    TruthTracker,
)


def test_truth_tracker_accepts_non_conflicting_facts() -> None:
    tracker = TruthTracker()
    fact = Fact.create("Dog", "IS_A", "Animal", confidence=0.95, fact_id="fact-1")

    statuses = tracker.assign_statuses([fact])

    assert statuses == {"fact-1": VALIDATION_ACCEPTED}


def test_truth_tracker_marks_lower_confidence_conflict() -> None:
    tracker = TruthTracker()
    high_confidence = Fact.create(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        fact_id="fact-high",
    )
    low_confidence = Fact.create(
        "Dog",
        "IS_A",
        "Vehicle",
        confidence=0.05,
        fact_id="fact-low",
    )

    statuses = tracker.assign_statuses([low_confidence, high_confidence])

    assert statuses["fact-high"] == VALIDATION_ACCEPTED
    assert statuses["fact-low"] == VALIDATION_CONFLICT


def test_truth_tracker_does_not_conflict_different_relations() -> None:
    tracker = TruthTracker()
    first = Fact.create("Dog", "IS_A", "Animal", confidence=0.95, fact_id="first")
    second = Fact.create(
        "Dog",
        "HAS_PROPERTY",
        "Friendly",
        confidence=0.8,
        fact_id="second",
    )

    statuses = tracker.assign_statuses([first, second])

    assert statuses == {
        "first": VALIDATION_ACCEPTED,
        "second": VALIDATION_ACCEPTED,
    }
