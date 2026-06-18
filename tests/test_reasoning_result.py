"""Tests for Sigma Reasoning results."""

from __future__ import annotations

import pytest

from reasoning import REASONING_TRANSITIVE, ReasoningResult


def test_reasoning_result_exports_required_shape() -> None:
    result = ReasoningResult(
        source_fact_1="Dog IS_A Animal",
        source_fact_2="Animal IS_A LivingThing",
        conclusion="Dog IS_A LivingThing",
        confidence=0.9,
        inference_chain=("Dog IS_A Animal", "Animal IS_A LivingThing"),
    )

    assert result.to_dict() == {
        "source_fact_1": "Dog IS_A Animal",
        "source_fact_2": "Animal IS_A LivingThing",
        "conclusion": "Dog IS_A LivingThing",
        "confidence": 0.9,
        "reasoning_type": REASONING_TRANSITIVE,
        "inferred": True,
        "inference_chain": ("Dog IS_A Animal", "Animal IS_A LivingThing"),
    }


def test_reasoning_result_rejects_empty_conclusion() -> None:
    with pytest.raises(ValueError, match="conclusion"):
        ReasoningResult(
            source_fact_1="Dog IS_A Animal",
            source_fact_2="Animal IS_A LivingThing",
            conclusion="",
            confidence=0.9,
        )


def test_reasoning_result_rejects_invalid_confidence() -> None:
    with pytest.raises(ValueError, match="confidence"):
        ReasoningResult(
            source_fact_1="Dog IS_A Animal",
            source_fact_2="Animal IS_A LivingThing",
            conclusion="Dog IS_A LivingThing",
            confidence=1.5,
        )
