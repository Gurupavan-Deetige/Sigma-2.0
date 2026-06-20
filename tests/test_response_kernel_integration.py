"""Tests for Sigma Response integration with the Kernel event bus."""

from __future__ import annotations

from kernel import SigmaKernel
from knowledge import KnowledgeGraph, KnowledgeManager
from language import LANGUAGE_PROCESSING_COMPLETED, LanguageManager
from memory import MEMORY_STORE, LongTermMemory, MemoryManager, ShortTermMemory
from protocol import PROTOCOL_VERSION
from reasoning import ReasoningManager
from response import (
    RESPONSE_GENERATED,
    RESPONSE_REQUEST_RECEIVED,
    ResponseManager,
)


def test_response_pipeline_publishes_protocol_events(tmp_path) -> None:
    kernel = SigmaKernel()
    memory_manager = MemoryManager(
        stm=ShortTermMemory(),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
        kernel=kernel,
    )
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"),
        kernel=kernel,
    )
    manager = ResponseManager(
        language_manager=LanguageManager(kernel=kernel),
        memory_manager=memory_manager,
        knowledge_manager=knowledge_manager,
        reasoning_manager=ReasoningManager(knowledge_manager, kernel=kernel),
        kernel=kernel,
    )
    received_events: list[dict] = []

    for event_name in (
        RESPONSE_REQUEST_RECEIVED,
        LANGUAGE_PROCESSING_COMPLETED,
        MEMORY_STORE,
        RESPONSE_GENERATED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    manager.respond("My name is Gurupavan")

    assert [event["event"] for event in received_events] == [
        RESPONSE_REQUEST_RECEIVED,
        LANGUAGE_PROCESSING_COMPLETED,
        MEMORY_STORE,
        RESPONSE_GENERATED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)
    assert received_events[-1]["payload"]["response_text"] == (
        "I have stored your name as Gurupavan."
    )
