"""Tests for Sigma Memory Consolidation."""

from __future__ import annotations

from datetime import datetime, timezone

from kernel import SigmaKernel
from memory import (
    MEMORY_ARCHIVED,
    MEMORY_DECAY_APPLIED,
    MEMORY_RESTORED,
    ArchiveManager,
    LongTermMemory,
    MemoryConsolidationManager,
    MemoryManager,
    MemoryRecord,
    MemoryType,
    ShortTermMemory,
    should_archive_memory,
)


def test_memory_decay_rule_archives_old_low_importance_memory() -> None:
    record = MemoryRecord(
        id="old-memory",
        content="Low value memory",
        importance=1,
        confidence=1.0,
        source="test",
        timestamp="2026-01-01T00:00:00+00:00",
        last_accessed="2026-01-01T00:00:00+00:00",
    )

    assert should_archive_memory(
        record,
        now=datetime(2026, 2, 5, tzinfo=timezone.utc),
    ) is True


def test_memory_consolidation_archives_and_restores_memory(tmp_path) -> None:
    kernel = SigmaKernel()
    memory_manager = MemoryManager(
        stm=ShortTermMemory(),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
        kernel=kernel,
    )
    archive_manager = ArchiveManager(tmp_path / "sigma_archive.db")
    consolidation = MemoryConsolidationManager(
        memory_manager=memory_manager,
        archive_manager=archive_manager,
        kernel=kernel,
    )
    old_record = MemoryRecord(
        id="old-memory",
        content="Low value memory",
        importance=1,
        confidence=1.0,
        source="test",
        timestamp="2026-01-01T00:00:00+00:00",
        last_accessed="2026-01-01T00:00:00+00:00",
    )
    memory_manager.ltm.store_memory(old_record)

    archived = consolidation.apply_decay(
        now=datetime(2026, 2, 5, tzinfo=timezone.utc),
    )
    retrieved = consolidation.retrieve_memory(old_record.id, MemoryType.LTM)
    restored = consolidation.restore_memory(old_record.id, MemoryType.LTM)

    assert archived == [old_record]
    assert retrieved is not None
    assert retrieved.content == "Low value memory"
    assert restored.id == old_record.id
    assert archive_manager.retrieve_memory(old_record.id) is None
    assert memory_manager.retrieve_memory(old_record.id, MemoryType.LTM) is not None


def test_memory_consolidation_publishes_events(tmp_path) -> None:
    kernel = SigmaKernel()
    memory_manager = MemoryManager(
        stm=ShortTermMemory(),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
        kernel=kernel,
    )
    archive_manager = ArchiveManager(tmp_path / "sigma_archive.db")
    consolidation = MemoryConsolidationManager(
        memory_manager=memory_manager,
        archive_manager=archive_manager,
        kernel=kernel,
    )
    old_record = MemoryRecord(
        id="event-memory",
        content="Event memory",
        importance=1,
        confidence=1.0,
        source="test",
        timestamp="2026-01-01T00:00:00+00:00",
        last_accessed="2026-01-01T00:00:00+00:00",
    )
    memory_manager.ltm.store_memory(old_record)
    received_events: list[str] = []

    for event_name in (MEMORY_ARCHIVED, MEMORY_DECAY_APPLIED, MEMORY_RESTORED):
        kernel.event_bus.register_listener(
            event_name,
            lambda event: received_events.append(event["event"]),
        )

    consolidation.apply_decay(now=datetime(2026, 2, 5, tzinfo=timezone.utc))
    consolidation.restore_memory(old_record.id)

    assert received_events == [
        MEMORY_ARCHIVED,
        MEMORY_DECAY_APPLIED,
        MEMORY_RESTORED,
    ]
