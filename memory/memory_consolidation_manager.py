"""Memory consolidation manager for Sigma Memory Consolidation Phase 12."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from kernel.kernel import SigmaKernel
from memory.archive_manager import ArchiveManager
from memory.memory_decay import should_archive_memory
from memory.memory_events import (
    MEMORY_ARCHIVED,
    MEMORY_DECAY_APPLIED,
    MEMORY_RESTORED,
    create_memory_event,
)
from memory.memory_manager import MemoryManager
from memory.memory_record import MemoryRecord
from memory.memory_types import MemoryType
from protocol import ProtocolEvent


class MemoryConsolidationManager:
    """Apply memory decay and move old low-value memories to archive storage."""

    def __init__(
        self,
        memory_manager: MemoryManager,
        archive_manager: ArchiveManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.memory_manager = memory_manager
        self.archive_manager = archive_manager or ArchiveManager()
        self.kernel = kernel or memory_manager.kernel or SigmaKernel()

    def apply_decay(
        self,
        memory_type: MemoryType = MemoryType.LTM,
        now: datetime | None = None,
    ) -> list[MemoryRecord]:
        """Archive low-importance memories that have been inactive for too long."""

        archived: list[MemoryRecord] = []
        for record in self.memory_manager.list_memories(memory_type):
            if not should_archive_memory(record, now=now):
                continue

            self.archive_manager.archive_memory(record)
            self.memory_manager.delete_memory(record.id, memory_type=memory_type)
            archived.append(record)
            self._publish(
                MEMORY_ARCHIVED,
                {
                    "memory_id": record.id,
                    "memory_type": memory_type.value,
                },
            )

        self._publish(
            MEMORY_DECAY_APPLIED,
            {
                "memory_type": memory_type.value,
                "archived_count": len(archived),
            },
        )
        return archived

    def retrieve_memory(
        self,
        memory_id: str,
        memory_type: MemoryType = MemoryType.LTM,
    ) -> MemoryRecord | None:
        """Retrieve active memory first, then transparently search the archive."""

        active = self.memory_manager.retrieve_memory(memory_id, memory_type=memory_type)
        if active is not None:
            return active

        return self.archive_manager.retrieve_memory(memory_id)

    def restore_memory(
        self,
        memory_id: str,
        memory_type: MemoryType = MemoryType.LTM,
    ) -> MemoryRecord:
        """Restore an archived memory back into active memory."""

        record = self.archive_manager.retrieve_memory(memory_id)
        if record is None:
            raise KeyError(f"Archived memory '{memory_id}' is not stored.")

        self.memory_manager.store_memory(
            record.content,
            memory_type=memory_type,
            source=record.source,
            importance=record.importance,
            confidence=record.confidence,
            memory_id=record.id,
        )
        self.archive_manager.delete_memory(memory_id)
        self._publish(
            MEMORY_RESTORED,
            {
                "memory_id": memory_id,
                "memory_type": memory_type.value,
            },
        )
        return record

    def list_archived_memories(self) -> list[MemoryRecord]:
        """Return all archived memories."""

        return self.archive_manager.list_memories()

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_memory_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)
