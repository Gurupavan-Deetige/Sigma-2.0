"""Short-Term Memory storage for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from collections import OrderedDict

from memory.memory_record import MemoryRecord
from memory.memory_validator import validate_memory_id, validate_memory_record


class ShortTermMemory:
    """In-memory FIFO store for recent memories."""

    def __init__(self, capacity: int = 100) -> None:
        if capacity <= 0:
            raise ValueError("STM capacity must be greater than zero.")

        self.capacity = capacity
        self._memories: OrderedDict[str, MemoryRecord] = OrderedDict()

    def add_memory(self, record: MemoryRecord) -> MemoryRecord:
        """Add a memory and remove the oldest memory when capacity is full."""

        validate_memory_record(record)

        if record.id not in self._memories and len(self._memories) >= self.capacity:
            self._memories.popitem(last=False)

        self._memories[record.id] = record
        return record

    def get_memory(self, memory_id: str) -> MemoryRecord | None:
        """Return a memory by ID."""

        validate_memory_id(memory_id)
        record = self._memories.get(memory_id)

        if record is not None:
            record.touch()

        return record

    def remove_memory(self, memory_id: str) -> MemoryRecord | None:
        """Remove and return a memory by ID."""

        validate_memory_id(memory_id)
        return self._memories.pop(memory_id, None)

    def list_memories(self) -> list[MemoryRecord]:
        """Return all memories in FIFO order."""

        return list(self._memories.values())

    def clear(self) -> None:
        """Remove all short-term memories."""

        self._memories.clear()
