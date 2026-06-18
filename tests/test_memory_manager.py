"""Tests for Sigma Memory Manager."""

from __future__ import annotations

from memory import (
    LongTermMemory,
    MemoryManager,
    MemoryType,
    ShortTermMemory,
    run_memory_demo,
)


def create_test_memory_manager(tmp_path) -> MemoryManager:
    return MemoryManager(
        stm=ShortTermMemory(capacity=2),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
    )


def test_memory_manager_stores_and_retrieves_stm_memory(tmp_path) -> None:
    manager = create_test_memory_manager(tmp_path)

    record = manager.store_memory("My name is Gurupavan", memory_type=MemoryType.STM)
    retrieved = manager.retrieve_memory(record.id, memory_type=MemoryType.STM)

    assert retrieved == record
    assert record.importance == 3


def test_memory_manager_stores_and_retrieves_ltm_memory(tmp_path) -> None:
    manager = create_test_memory_manager(tmp_path)

    record = manager.store_memory(
        "Sigma project goal",
        memory_type=MemoryType.LTM,
        source="test",
    )
    retrieved = manager.retrieve_memory(record.id, memory_type=MemoryType.LTM)

    assert retrieved is not None
    assert retrieved.content == "Sigma project goal"
    assert retrieved.source == "test"


def test_memory_manager_archives_stm_memory_to_ltm(tmp_path) -> None:
    manager = create_test_memory_manager(tmp_path)
    record = manager.store_memory("Archive this memory", memory_type=MemoryType.STM)

    archived = manager.archive_memory(record.id)

    assert archived.id == record.id
    assert manager.retrieve_memory(record.id, memory_type=MemoryType.STM) is None
    assert manager.retrieve_memory(record.id, memory_type=MemoryType.LTM) is not None


def test_memory_manager_updates_ltm_memory(tmp_path) -> None:
    manager = create_test_memory_manager(tmp_path)
    record = manager.store_memory("Old memory", memory_type=MemoryType.LTM)

    updated = manager.update_memory(
        record.id,
        memory_type=MemoryType.LTM,
        content="Updated memory",
        importance=8,
        confidence=0.8,
    )

    assert updated.content == "Updated memory"
    assert updated.importance == 8
    assert updated.confidence == 0.8


def test_memory_manager_deletes_ltm_memory(tmp_path) -> None:
    manager = create_test_memory_manager(tmp_path)
    record = manager.store_memory("Delete from LTM", memory_type=MemoryType.LTM)

    manager.delete_memory(record.id, memory_type=MemoryType.LTM)

    assert manager.retrieve_memory(record.id, memory_type=MemoryType.LTM) is None


def test_memory_demo_stores_and_retrieves_demo_memory(tmp_path) -> None:
    messages: list[str] = []
    manager = create_test_memory_manager(tmp_path)

    retrieved = run_memory_demo(manager, output=messages.append)

    assert retrieved is not None
    assert retrieved.content == "My name is Gurupavan"
    assert messages == [
        "Stored: My name is Gurupavan",
        "Retrieved: My name is Gurupavan",
    ]
