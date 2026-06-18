"""Tests for Sigma Reasoning Manager."""

from __future__ import annotations

import pytest

from knowledge import KnowledgeGraph, KnowledgeManager
from reasoning import (
    REASONING_TRANSITIVE,
    ReasoningLimitError,
    ReasoningLimits,
    ReasoningManager,
    ReasoningResult,
    run_reasoning_demo,
)


def create_reasoning_manager(tmp_path) -> tuple[KnowledgeManager, ReasoningManager]:
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    )
    reasoning_manager = ReasoningManager(knowledge_manager)
    return knowledge_manager, reasoning_manager


def test_reasoning_manager_infers_and_lists_results(tmp_path) -> None:
    knowledge_manager, reasoning_manager = create_reasoning_manager(tmp_path)
    knowledge_manager.store_fact("Dog", "IS_A", "Animal", confidence=0.95)
    knowledge_manager.store_fact("Animal", "IS_A", "LivingThing", confidence=0.95)

    results = reasoning_manager.infer_entity("Dog")

    assert [result.conclusion for result in results] == ["Dog IS_A LivingThing"]
    assert reasoning_manager.list_inferences() == results


def test_reasoning_manager_does_not_store_inferred_facts(tmp_path) -> None:
    knowledge_manager, reasoning_manager = create_reasoning_manager(tmp_path)
    knowledge_manager.store_fact("Dog", "IS_A", "Animal")
    knowledge_manager.store_fact("Animal", "IS_A", "LivingThing")

    reasoning_manager.infer_entity("Dog")

    assert knowledge_manager.get_facts(
        entity="Dog",
        relation="IS_A",
        target="LivingThing",
    ) == []


def test_reasoning_manager_validates_reasoning_results(tmp_path) -> None:
    _, reasoning_manager = create_reasoning_manager(tmp_path)
    result = ReasoningResult(
        source_fact_1="Dog IS_A Animal",
        source_fact_2="Animal IS_A LivingThing",
        conclusion="Dog IS_A LivingThing",
        confidence=0.9,
        reasoning_type=REASONING_TRANSITIVE,
        inference_chain=("Dog IS_A Animal", "Animal IS_A LivingThing"),
    )

    assert reasoning_manager.validate_reasoning(result) is True


def test_reasoning_manager_rejects_non_inferred_results(tmp_path) -> None:
    _, reasoning_manager = create_reasoning_manager(tmp_path)
    result = ReasoningResult(
        source_fact_1="Dog IS_A Animal",
        source_fact_2="Animal IS_A LivingThing",
        conclusion="Dog IS_A LivingThing",
        confidence=0.9,
        inferred=False,
        inference_chain=("Dog IS_A Animal", "Animal IS_A LivingThing"),
    )

    with pytest.raises(ValueError, match="inferred"):
        reasoning_manager.validate_reasoning(result)


def test_reasoning_manager_publishes_limit_event_before_raising(tmp_path) -> None:
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    )
    knowledge_manager.store_fact("Dog", "IS_A", "Animal")
    knowledge_manager.store_fact("Animal", "IS_A", "LivingThing")
    reasoning_manager = ReasoningManager(
        knowledge_manager,
        limits=ReasoningLimits(max_depth=1),
    )
    received_events: list[str] = []
    knowledge_manager.kernel.event_bus.register_listener(
        "REASONING_LIMIT_REACHED",
        lambda event: received_events.append(event["event"]),
    )

    with pytest.raises(ReasoningLimitError):
        reasoning_manager.infer_entity("Dog")

    assert received_events == ["REASONING_LIMIT_REACHED"]


def test_reasoning_demo_outputs_inference_chain(tmp_path) -> None:
    messages: list[str] = []
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    )

    results = run_reasoning_demo(knowledge_manager, output=messages.append)

    assert [result.conclusion for result in results] == ["Dog IS_A LivingThing"]
    assert messages == [
        "Source Facts:",
        "- Dog IS_A Animal",
        "- Animal IS_A LivingThing",
        "Inference Chain:",
        "Dog IS_A Animal -> Animal IS_A LivingThing",
        "Final Conclusion: Dog IS_A LivingThing",
    ]
