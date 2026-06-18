"""Tests for Sigma Language Manager."""

from __future__ import annotations

from language import (
    RETRIEVE_MEMORY,
    STORE_KNOWLEDGE,
    STORE_MEMORY,
    LanguageManager,
    run_language_demo,
)


def test_language_manager_processes_store_memory_input() -> None:
    manager = LanguageManager()

    result = manager.process("My name is Gurupavan")

    assert result.intent == STORE_MEMORY
    assert result.entities == ["Gurupavan"]
    assert manager.list_results() == [result]


def test_language_manager_processes_store_knowledge_input() -> None:
    manager = LanguageManager()

    result = manager.process("Dog is an Animal")

    assert result.intent == STORE_KNOWLEDGE
    assert result.entities == ["Dog", "Animal"]


def test_language_demo_outputs_expected_results() -> None:
    messages: list[str] = []
    manager = LanguageManager()

    results = run_language_demo(manager, output=messages.append)

    assert [result.intent for result in results] == [
        STORE_MEMORY,
        STORE_KNOWLEDGE,
        RETRIEVE_MEMORY,
    ]
    assert messages == [
        "Input: My name is Gurupavan",
        "Intent: STORE_MEMORY",
        "Entity: Gurupavan",
        "Input: Dog is an Animal",
        "Intent: STORE_KNOWLEDGE",
        "Entities:",
        "Dog",
        "Animal",
        "Input: What is my name?",
        "Intent: RETRIEVE_MEMORY",
    ]
