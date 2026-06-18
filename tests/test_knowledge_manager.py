"""Tests for Sigma Knowledge Manager."""

from __future__ import annotations

import pytest

from knowledge import (
    VALIDATION_ACCEPTED,
    VALIDATION_CONFLICT,
    KnowledgeGraph,
    KnowledgeManager,
    run_knowledge_demo,
)


def create_test_knowledge_manager(tmp_path) -> KnowledgeManager:
    return KnowledgeManager(graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"))


def test_knowledge_manager_creates_entities_and_relationships(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)

    entity = manager.create_entity("Dog", entity_type="animal")
    relationship = manager.create_relationship("IS_A", "Category relationship")

    assert manager.get_entity("Dog") == entity
    assert manager.list_relationships() == [relationship]


def test_knowledge_manager_stores_and_retrieves_direct_facts(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)
    manager.create_entity("Dog")
    manager.create_entity("Animal")
    manager.create_relationship("IS_A")

    fact = manager.store_fact("Dog", "IS_A", "Animal", confidence=0.95)
    retrieved_facts = manager.get_facts(entity="Dog", relation="IS_A")

    assert retrieved_facts == [fact]
    assert retrieved_facts[0].validation_status == VALIDATION_ACCEPTED


def test_knowledge_manager_keeps_conflicting_facts_and_marks_lower_confidence(
    tmp_path,
) -> None:
    manager = create_test_knowledge_manager(tmp_path)

    low = manager.store_fact(
        "Dog",
        "IS_A",
        "Vehicle",
        confidence=0.05,
        fact_id="dog-vehicle",
    )
    high = manager.store_fact(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        fact_id="dog-animal",
    )

    facts = {fact.id: fact for fact in manager.get_facts(entity="Dog", relation="IS_A")}

    assert set(facts) == {low.id, high.id}
    assert facts["dog-animal"].validation_status == VALIDATION_ACCEPTED
    assert facts["dog-vehicle"].validation_status == VALIDATION_CONFLICT


def test_knowledge_manager_updates_fact(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)
    fact = manager.store_fact("Apple", "IS_A", "Object", confidence=0.5)

    updated = manager.update_fact(
        fact.id,
        target="Fruit",
        confidence=0.9,
        source="correction",
    )

    assert updated.target == "Fruit"
    assert updated.confidence == 0.9
    assert updated.source == "correction"


def test_knowledge_manager_deletes_fact(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)
    fact = manager.store_fact("Apple", "IS_A", "Fruit")

    manager.delete_fact(fact.id)

    assert manager.get_facts(entity="Apple", relation="IS_A") == []


def test_knowledge_manager_does_not_infer_transitive_facts(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)
    manager.store_fact("Dog", "IS_A", "Animal")
    manager.store_fact("Animal", "IS_A", "LivingThing")

    dog_facts = manager.get_facts(entity="Dog", relation="IS_A")

    assert [fact.target for fact in dog_facts] == ["Animal"]
    assert manager.get_facts(entity="Dog", relation="IS_A", target="LivingThing") == []


def test_knowledge_manager_rejects_missing_fact_updates(tmp_path) -> None:
    manager = create_test_knowledge_manager(tmp_path)

    with pytest.raises(KeyError, match="not stored"):
        manager.update_fact("missing-fact", target="Animal")


def test_knowledge_demo_stores_and_retrieves_direct_facts(tmp_path) -> None:
    messages: list[str] = []
    manager = create_test_knowledge_manager(tmp_path)

    facts = run_knowledge_demo(manager, output=messages.append)

    assert [fact.target for fact in facts] == ["Animal", "LivingThing"]
    assert messages == [
        "Stored: Dog IS_A Animal",
        "Stored: Animal IS_A LivingThing",
        "Retrieved: Dog IS_A Animal",
        "Retrieved: Animal IS_A LivingThing",
    ]
