"""Tests for Sigma Reasoning inference engine."""

from __future__ import annotations

import pytest

from knowledge import KnowledgeGraph, KnowledgeManager
from reasoning import InferenceEngine, ReasoningCycleError


def create_knowledge_manager(tmp_path) -> KnowledgeManager:
    return KnowledgeManager(graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"))


def test_inference_engine_infers_transitive_is_a_fact(tmp_path) -> None:
    manager = create_knowledge_manager(tmp_path)
    manager.store_fact("Dog", "IS_A", "Animal", confidence=0.95)
    manager.store_fact("Animal", "IS_A", "LivingThing", confidence=0.95)
    engine = InferenceEngine(manager)

    results = engine.infer_entity("Dog")

    assert [result.conclusion for result in results] == ["Dog IS_A LivingThing"]
    assert results[0].inference_chain == (
        "Dog IS_A Animal",
        "Animal IS_A LivingThing",
    )


def test_inference_engine_can_infer_multiple_depths(tmp_path) -> None:
    manager = create_knowledge_manager(tmp_path)
    manager.store_fact("Dog", "IS_A", "Animal")
    manager.store_fact("Animal", "IS_A", "LivingThing")
    manager.store_fact("LivingThing", "IS_A", "Being")
    engine = InferenceEngine(manager)

    results = engine.infer_entity("Dog")

    assert [result.conclusion for result in results] == [
        "Dog IS_A LivingThing",
        "Dog IS_A Being",
    ]


def test_inference_engine_does_not_infer_non_is_a_relationships(tmp_path) -> None:
    manager = create_knowledge_manager(tmp_path)
    manager.store_fact("Wheel", "PART_OF", "Car")
    manager.store_fact("Car", "IS_A", "Vehicle")
    engine = InferenceEngine(manager)

    assert engine.infer_all() == []


def test_inference_engine_ignores_conflicting_facts(tmp_path) -> None:
    manager = create_knowledge_manager(tmp_path)
    manager.store_fact("Dog", "IS_A", "Vehicle", confidence=0.05)
    manager.store_fact("Dog", "IS_A", "Animal", confidence=0.95)
    manager.store_fact("Animal", "IS_A", "LivingThing", confidence=0.95)
    engine = InferenceEngine(manager)

    results = engine.infer_entity("Dog")

    assert [result.conclusion for result in results] == ["Dog IS_A LivingThing"]


def test_inference_engine_detects_cycles(tmp_path) -> None:
    manager = create_knowledge_manager(tmp_path)
    manager.store_fact("A", "IS_A", "B")
    manager.store_fact("B", "IS_A", "C")
    manager.store_fact("C", "IS_A", "A")
    engine = InferenceEngine(manager)

    with pytest.raises(ReasoningCycleError, match="cycle detected"):
        engine.infer_all()
