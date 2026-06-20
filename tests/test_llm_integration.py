"""Tests for Sigma Local LLM Integration."""

from __future__ import annotations

import pytest

from conversation import ConversationHistory, ConversationManager
from kernel import SigmaKernel
from knowledge import KnowledgeGraph, KnowledgeManager
from memory import LongTermMemory, MemoryManager, MemoryType, ShortTermMemory
from models import (
    LLM_CONTEXT_BUILT,
    LLM_FAILED,
    LLM_REQUESTED,
    LLM_RESPONSE_RECEIVED,
    ContextBuilder,
    LLMManager,
    LocalLLMProvider,
    RetrievalService,
    create_llm_event,
)
from protocol import PROTOCOL_VERSION, validate_event


def create_llm_dependencies(tmp_path):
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
    conversation_manager = ConversationManager(
        history=ConversationHistory(tmp_path / "sigma_conversation.db"),
        kernel=kernel,
    )
    return kernel, memory_manager, knowledge_manager, conversation_manager


def test_retrieval_service_collects_context_through_managers(tmp_path) -> None:
    _, memory_manager, knowledge_manager, conversation_manager = create_llm_dependencies(
        tmp_path
    )
    memory_manager.store_memory("Sigma is my AIOS", memory_type=MemoryType.LTM)
    knowledge_manager.store_fact("Sigma", "IS_A", "AIOS")
    session = conversation_manager.start_session(session_id="llm-session")
    conversation_manager.process_user_message(session.id, "My project is Sigma")
    service = RetrievalService(
        memory_manager=memory_manager,
        knowledge_manager=knowledge_manager,
        conversation_manager=conversation_manager,
    )

    result = service.collect("Sigma", session_id=session.id)

    assert result.memories[0]["content"] == "Sigma is my AIOS"
    assert result.knowledge[0]["entity"] == "Sigma"
    assert len(result.conversation) > 0


def test_llm_manager_builds_context_and_receives_local_response(tmp_path) -> None:
    kernel, memory_manager, knowledge_manager, conversation_manager = create_llm_dependencies(
        tmp_path
    )
    memory_manager.store_memory("Sigma is my AIOS", memory_type=MemoryType.LTM)
    retrieval_service = RetrievalService(
        memory_manager=memory_manager,
        knowledge_manager=knowledge_manager,
        conversation_manager=conversation_manager,
    )
    manager = LLMManager(
        retrieval_service=retrieval_service,
        context_builder=ContextBuilder(),
        provider=LocalLLMProvider(),
        kernel=kernel,
    )
    received_events: list[dict] = []

    for event_name in (LLM_REQUESTED, LLM_CONTEXT_BUILT, LLM_RESPONSE_RECEIVED):
        kernel.event_bus.register_listener(event_name, received_events.append)

    response = manager.request("Sigma", model_name="TinyLlama")

    assert response.success is True
    assert "Local helper response prepared" in response.response_text
    assert [event["event"] for event in received_events] == [
        LLM_REQUESTED,
        LLM_CONTEXT_BUILT,
        LLM_RESPONSE_RECEIVED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_llm_manager_reports_unsupported_local_model_failure(tmp_path) -> None:
    kernel, memory_manager, knowledge_manager, conversation_manager = create_llm_dependencies(
        tmp_path
    )
    manager = LLMManager(
        retrieval_service=RetrievalService(
            memory_manager=memory_manager,
            knowledge_manager=knowledge_manager,
            conversation_manager=conversation_manager,
        ),
        kernel=kernel,
    )
    received_events: list[str] = []
    kernel.event_bus.register_listener(
        LLM_FAILED,
        lambda event: received_events.append(event["event"]),
    )

    response = manager.request("Sigma", model_name="RemoteCloudModel")

    assert response.success is False
    assert "Unsupported local model" in response.response_text
    assert received_events == [LLM_FAILED]


def test_llm_event_helper_is_protocol_compliant() -> None:
    event = create_llm_event(LLM_REQUESTED, payload={"query": "Sigma"})

    assert validate_event(event) is True


def test_llm_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown LLM event"):
        create_llm_event("LLM_UNKNOWN", payload={})
