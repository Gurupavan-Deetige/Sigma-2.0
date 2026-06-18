"""Tests for Sigma Knowledge integration with the Kernel event bus."""

from __future__ import annotations

from kernel import SigmaKernel
from knowledge import (
    KNOWLEDGE_ENTITY_CREATED,
    KNOWLEDGE_FACT_DELETED,
    KNOWLEDGE_FACT_STORED,
    KNOWLEDGE_FACT_UPDATED,
    KNOWLEDGE_RELATIONSHIP_CREATED,
    KnowledgeGraph,
    KnowledgeManager,
)
from protocol import PROTOCOL_VERSION


def create_kernel_knowledge_manager(tmp_path) -> tuple[SigmaKernel, KnowledgeManager]:
    kernel = SigmaKernel()
    manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"),
        kernel=kernel,
    )
    return kernel, manager


def test_knowledge_entity_creation_publishes_protocol_event(tmp_path) -> None:
    kernel, manager = create_kernel_knowledge_manager(tmp_path)
    received_events: list[dict] = []
    kernel.event_bus.register_listener(KNOWLEDGE_ENTITY_CREATED, received_events.append)

    entity = manager.create_entity("Dog", entity_type="animal")

    assert len(received_events) == 1
    assert received_events[0]["version"] == PROTOCOL_VERSION
    assert received_events[0]["event"] == KNOWLEDGE_ENTITY_CREATED
    assert received_events[0]["payload"]["entity_id"] == entity.id


def test_knowledge_actions_publish_protocol_events(tmp_path) -> None:
    kernel, manager = create_kernel_knowledge_manager(tmp_path)
    received_event_names: list[str] = []

    for event_name in (
        KNOWLEDGE_ENTITY_CREATED,
        KNOWLEDGE_RELATIONSHIP_CREATED,
        KNOWLEDGE_FACT_STORED,
        KNOWLEDGE_FACT_UPDATED,
        KNOWLEDGE_FACT_DELETED,
    ):
        kernel.event_bus.register_listener(
            event_name,
            lambda event: received_event_names.append(event["event"]),
        )

    manager.create_entity("Dog")
    manager.create_relationship("IS_A")
    fact = manager.store_fact("Dog", "IS_A", "Animal")
    manager.update_fact(fact.id, confidence=0.8)
    manager.delete_fact(fact.id)

    assert received_event_names == [
        KNOWLEDGE_ENTITY_CREATED,
        KNOWLEDGE_RELATIONSHIP_CREATED,
        KNOWLEDGE_FACT_STORED,
        KNOWLEDGE_FACT_UPDATED,
        KNOWLEDGE_FACT_DELETED,
    ]
