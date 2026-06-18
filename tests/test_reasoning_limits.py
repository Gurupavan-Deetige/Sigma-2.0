"""Tests for Sigma Reasoning limits."""

from __future__ import annotations

import pytest

from knowledge import KnowledgeGraph, KnowledgeManager
from reasoning import (
    MAX_DEPTH,
    MAX_INFERENCES,
    MAX_REASONING_TIME_SECONDS,
    InferenceEngine,
    ReasoningLimitError,
    ReasoningLimits,
)


def create_reasoning_knowledge(tmp_path) -> KnowledgeManager:
    manager = KnowledgeManager(graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"))
    manager.store_fact("Dog", "IS_A", "Animal")
    manager.store_fact("Animal", "IS_A", "LivingThing")
    manager.store_fact("LivingThing", "IS_A", "Being")
    return manager


def test_reasoning_limit_constants_are_phase_five_defaults() -> None:
    assert MAX_DEPTH == 10
    assert MAX_INFERENCES == 100
    assert MAX_REASONING_TIME_SECONDS == 5.0


def test_reasoning_limits_reject_invalid_values() -> None:
    with pytest.raises(ValueError, match="max_depth"):
        ReasoningLimits(max_depth=0)


def test_inference_engine_enforces_depth_limit(tmp_path) -> None:
    manager = create_reasoning_knowledge(tmp_path)
    engine = InferenceEngine(
        manager,
        limits=ReasoningLimits(max_depth=1),
    )

    with pytest.raises(ReasoningLimitError, match="depth limit"):
        engine.infer_entity("Dog")


def test_inference_engine_enforces_inference_limit(tmp_path) -> None:
    manager = create_reasoning_knowledge(tmp_path)
    engine = InferenceEngine(
        manager,
        limits=ReasoningLimits(max_inferences=1),
    )

    with pytest.raises(ReasoningLimitError, match="inference limit"):
        engine.infer_entity("Dog")
