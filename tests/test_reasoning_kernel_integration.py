"""Tests for Sigma Reasoning integration with the Kernel event bus."""

from __future__ import annotations

from kernel import SigmaKernel
from knowledge import KnowledgeGraph, KnowledgeManager
from protocol import PROTOCOL_VERSION
from reasoning import (
    REASONING_COMPLETED,
    REASONING_INFERENCE_CREATED,
    REASONING_STARTED,
    ReasoningManager,
)


def test_reasoning_actions_publish_protocol_events(tmp_path) -> None:
    kernel = SigmaKernel()
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"),
        kernel=kernel,
    )
    reasoning_manager = ReasoningManager(knowledge_manager, kernel=kernel)
    received_events: list[dict] = []

    for event_name in (
        REASONING_STARTED,
        REASONING_INFERENCE_CREATED,
        REASONING_COMPLETED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    knowledge_manager.store_fact("Dog", "IS_A", "Animal", confidence=0.95)
    knowledge_manager.store_fact("Animal", "IS_A", "LivingThing", confidence=0.95)
    reasoning_manager.infer_entity("Dog")

    assert [event["event"] for event in received_events] == [
        REASONING_STARTED,
        REASONING_INFERENCE_CREATED,
        REASONING_COMPLETED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)
    assert received_events[1]["payload"]["conclusion"] == "Dog IS_A LivingThing"
