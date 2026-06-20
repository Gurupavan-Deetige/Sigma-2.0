"""Tests for Sigma Response Manager."""

from __future__ import annotations

from kernel import SigmaKernel
from knowledge import KnowledgeGraph, KnowledgeManager
from language import LanguageManager
from memory import LongTermMemory, MemoryManager, MemoryType, ShortTermMemory
from reasoning import ReasoningManager
from response import ResponseManager, run_response_demo


def create_response_manager(tmp_path) -> tuple[ResponseManager, MemoryManager, KnowledgeManager]:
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
    response_manager = ResponseManager(
        language_manager=LanguageManager(kernel=kernel),
        memory_manager=memory_manager,
        knowledge_manager=knowledge_manager,
        reasoning_manager=ReasoningManager(knowledge_manager, kernel=kernel),
        kernel=kernel,
    )
    return response_manager, memory_manager, knowledge_manager


def test_response_manager_stores_and_retrieves_name_memory(tmp_path) -> None:
    manager, memory_manager, _ = create_response_manager(tmp_path)

    stored = manager.respond("My name is Gurupavan")
    retrieved = manager.respond("What is my name?")

    memories = memory_manager.list_memories(MemoryType.LTM)
    assert stored.response_text == "I have stored your name as Gurupavan."
    assert memories[0].content == "My name is Gurupavan"
    assert retrieved.response_text == "Your name is Gurupavan."
    assert retrieved.data["memory_id"] == stored.data["memory_id"]
    assert manager.list_responses() == [stored, retrieved]


def test_response_manager_stores_and_retrieves_knowledge(tmp_path) -> None:
    manager, _, knowledge_manager = create_response_manager(tmp_path)

    stored = manager.respond("Dog is an Animal")
    retrieved = manager.respond("What is Dog?")

    facts = knowledge_manager.get_facts(entity="Dog", relation="IS_A")
    assert stored.response_text == "I have stored that Dog is an Animal."
    assert [fact.target for fact in facts] == ["Animal"]
    assert retrieved.response_text == "Dog is an Animal."
    assert retrieved.data["facts"][0]["target"] == "Animal"


def test_response_manager_runs_reasoning_without_storing_inference(tmp_path) -> None:
    manager, _, knowledge_manager = create_response_manager(tmp_path)
    manager.respond("Dog is an Animal")
    manager.respond("Animal is a LivingThing")

    result = manager.respond("Reason about Dog")

    assert result.response_text == "I inferred that Dog is a LivingThing."
    assert knowledge_manager.get_facts(
        entity="Dog",
        relation="IS_A",
        target="LivingThing",
    ) == []


def test_response_manager_handles_unknown_intent(tmp_path) -> None:
    manager, _, _ = create_response_manager(tmp_path)

    result = manager.respond("blue window quickly")

    assert result.success is False
    assert result.response_text == "I do not understand that yet."


def test_response_demo_outputs_end_to_end_messages(tmp_path) -> None:
    manager, _, _ = create_response_manager(tmp_path)
    messages: list[str] = []

    results = run_response_demo(manager, output=messages.append)

    assert [result.response_text for result in results] == messages
    assert messages == [
        "I have stored your name as Gurupavan.",
        "Your name is Gurupavan.",
        "I have stored that Dog is an Animal.",
        "I have stored that Animal is a LivingThing.",
        "I inferred that Dog is a LivingThing.",
    ]
