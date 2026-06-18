"""Tests for Sigma Long-Term Memory."""

from __future__ import annotations

import sqlite3

import pytest

from memory import LongTermMemory, MemoryRecord


def test_ltm_stores_and_retrieves_memory(tmp_path) -> None:
    ltm = LongTermMemory(tmp_path / "sigma_memory.db")
    record = MemoryRecord.create(
        "Persistent memory",
        importance=4,
        confidence=0.9,
        source="test",
    )

    ltm.store_memory(record)
    retrieved = ltm.retrieve_memory(record.id)

    assert retrieved is not None
    assert retrieved.id == record.id
    assert retrieved.content == "Persistent memory"
    assert retrieved.importance == 4
    assert retrieved.confidence == 0.9


def test_ltm_updates_memory(tmp_path) -> None:
    ltm = LongTermMemory(tmp_path / "sigma_memory.db")
    record = MemoryRecord.create("Old content")
    ltm.store_memory(record)

    record.content = "Updated content"
    record.importance = 7
    ltm.update_memory(record)

    retrieved = ltm.retrieve_memory(record.id)
    assert retrieved is not None
    assert retrieved.content == "Updated content"
    assert retrieved.importance == 7


def test_ltm_deletes_memory(tmp_path) -> None:
    ltm = LongTermMemory(tmp_path / "sigma_memory.db")
    record = MemoryRecord.create("Delete me")
    ltm.store_memory(record)

    ltm.delete_memory(record.id)

    assert ltm.retrieve_memory(record.id) is None


def test_ltm_lists_memories(tmp_path) -> None:
    ltm = LongTermMemory(tmp_path / "sigma_memory.db")
    first = MemoryRecord.create("First persistent memory")
    second = MemoryRecord.create("Second persistent memory")

    ltm.store_memory(first)
    ltm.store_memory(second)

    assert [record.id for record in ltm.list_memories()] == [first.id, second.id]


def test_ltm_creates_sqlite_storage(tmp_path) -> None:
    db_path = tmp_path / "sigma_memory.db"

    LongTermMemory(db_path)

    assert db_path.exists()
    with sqlite3.connect(db_path) as connection:
        table_name = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'memories'"
        ).fetchone()

    assert table_name == ("memories",)


def test_ltm_rejects_updating_missing_memory(tmp_path) -> None:
    ltm = LongTermMemory(tmp_path / "sigma_memory.db")
    record = MemoryRecord.create("Missing memory")

    with pytest.raises(KeyError, match="not stored in LTM"):
        ltm.update_memory(record)
