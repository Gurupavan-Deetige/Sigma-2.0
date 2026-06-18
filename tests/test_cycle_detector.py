"""Tests for Sigma Reasoning cycle detection."""

from __future__ import annotations

import pytest

from knowledge import Fact
from reasoning import CycleDetector, ReasoningCycleError


def test_cycle_detector_allows_acyclic_is_a_facts() -> None:
    detector = CycleDetector()
    facts = [
        Fact.create("Dog", "IS_A", "Animal"),
        Fact.create("Animal", "IS_A", "LivingThing"),
    ]

    detector.ensure_no_cycles(facts)

    assert detector.has_cycle(facts) is False


def test_cycle_detector_detects_is_a_cycle() -> None:
    detector = CycleDetector()
    facts = [
        Fact.create("A", "IS_A", "B"),
        Fact.create("B", "IS_A", "C"),
        Fact.create("C", "IS_A", "A"),
    ]

    with pytest.raises(ReasoningCycleError, match="cycle detected"):
        detector.ensure_no_cycles(facts)

    assert detector.has_cycle(facts) is True
