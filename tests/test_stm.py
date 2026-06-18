"""Tests for Sigma Short-Term Memory."""

from __future__ import annotations

from memory import MemoryRecord, ShortTermMemory


def test_stm_adds_and_gets_memory() -> None:
    stm = ShortTermMemory(capacity=2)
    record = MemoryRecord.create("Remember this short-term item", source="test")

    stm.add_memory(record)

    assert stm.get_memory(record.id) == record
    assert stm.list_memories() == [record]


def test_stm_removes_oldest_memory_when_capacity_is_full() -> None:
    stm = ShortTermMemory(capacity=2)
    first = MemoryRecord.create("First memory")
    second = MemoryRecord.create("Second memory")
    third = MemoryRecord.create("Third memory")

    stm.add_memory(first)
    stm.add_memory(second)
    stm.add_memory(third)

    assert stm.get_memory(first.id) is None
    assert stm.list_memories() == [second, third]


def test_stm_clear_removes_all_memories() -> None:
    stm = ShortTermMemory()

    stm.add_memory(MemoryRecord.create("Temporary item"))
    stm.clear()

    assert stm.list_memories() == []
