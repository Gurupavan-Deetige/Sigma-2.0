"""Central interface for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from kernel.kernel import SigmaKernel
from memory.ltm import LongTermMemory
from memory.memory_events import (
    MEMORY_ARCHIVE,
    MEMORY_DELETE,
    MEMORY_RETRIEVE,
    MEMORY_STORE,
    MEMORY_UPDATE,
    create_memory_event,
    memory_payload,
)
from memory.memory_record import MemoryRecord
from memory.memory_scorer import score_memory
from memory.memory_types import MemoryType
from memory.memory_validator import (
    validate_confidence,
    validate_content,
    validate_importance,
    validate_memory_id,
    validate_memory_record,
)
from memory.stm import ShortTermMemory
from protocol import ProtocolEvent

OutputFunction = Callable[[str], None]


class MemoryManager:
    """Central memory interface for STM, LTM, validation, scoring, and events."""

    def __init__(
        self,
        stm: ShortTermMemory | None = None,
        ltm: LongTermMemory | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.stm = stm or ShortTermMemory()
        self.ltm = ltm or LongTermMemory()
        self.kernel = kernel

    def store_memory(
        self,
        content: str,
        memory_type: MemoryType = MemoryType.STM,
        source: str = "user",
        importance: int | None = None,
        confidence: float = 1.0,
        memory_id: str | None = None,
    ) -> MemoryRecord:
        """Store a memory in STM or LTM."""

        validate_content(content)
        validate_confidence(confidence)

        resolved_importance = score_memory(content) if importance is None else importance
        validate_importance(resolved_importance)

        record = MemoryRecord.create(
            content=content,
            importance=resolved_importance,
            confidence=confidence,
            source=source,
            memory_id=memory_id,
        )
        validate_memory_record(record)

        if memory_type == MemoryType.STM:
            self.stm.add_memory(record)
        elif memory_type == MemoryType.LTM:
            self.ltm.store_memory(record)
        else:
            raise ValueError(f"Unsupported memory type: {memory_type}")

        self._publish(MEMORY_STORE, memory_payload(record.id, memory_type))
        return record

    def retrieve_memory(
        self,
        memory_id: str,
        memory_type: MemoryType = MemoryType.STM,
    ) -> MemoryRecord | None:
        """Retrieve a memory from STM or LTM."""

        validate_memory_id(memory_id)

        if memory_type == MemoryType.STM:
            record = self.stm.get_memory(memory_id)
        elif memory_type == MemoryType.LTM:
            record = self.ltm.retrieve_memory(memory_id)
        else:
            raise ValueError(f"Unsupported memory type: {memory_type}")

        self._publish(
            MEMORY_RETRIEVE,
            memory_payload(memory_id, memory_type, found=record is not None),
        )
        return record

    def archive_memory(self, memory_id: str) -> MemoryRecord:
        """Move a memory from STM to LTM."""

        validate_memory_id(memory_id)
        record = self.stm.remove_memory(memory_id)

        if record is None:
            raise KeyError(f"Memory '{memory_id}' is not stored in STM.")

        self.ltm.store_memory(record)
        self._publish(MEMORY_ARCHIVE, memory_payload(memory_id, MemoryType.LTM))
        return record

    def update_memory(
        self,
        memory_id: str,
        memory_type: MemoryType = MemoryType.LTM,
        content: str | None = None,
        importance: int | None = None,
        confidence: float | None = None,
        source: str | None = None,
    ) -> MemoryRecord:
        """Update a memory in STM or LTM."""

        validate_memory_id(memory_id)
        record = self._get_memory_without_event(memory_id, memory_type)

        if record is None:
            raise KeyError(f"Memory '{memory_id}' is not stored in {memory_type.value}.")

        if content is not None:
            validate_content(content)
            record.content = content

        if importance is not None:
            validate_importance(importance)
            record.importance = importance

        if confidence is not None:
            validate_confidence(confidence)
            record.confidence = float(confidence)

        if source is not None:
            if not source.strip():
                raise ValueError("Memory source must be a non-empty string.")
            record.source = source

        record.touch()
        validate_memory_record(record)

        if memory_type == MemoryType.STM:
            self.stm.add_memory(record)
        elif memory_type == MemoryType.LTM:
            self.ltm.update_memory(record)
        else:
            raise ValueError(f"Unsupported memory type: {memory_type}")

        self._publish(MEMORY_UPDATE, memory_payload(memory_id, memory_type))
        return record

    def delete_memory(
        self,
        memory_id: str,
        memory_type: MemoryType = MemoryType.STM,
    ) -> None:
        """Delete a memory from STM or LTM."""

        validate_memory_id(memory_id)

        if memory_type == MemoryType.STM:
            self.stm.remove_memory(memory_id)
        elif memory_type == MemoryType.LTM:
            self.ltm.delete_memory(memory_id)
        else:
            raise ValueError(f"Unsupported memory type: {memory_type}")

        self._publish(MEMORY_DELETE, memory_payload(memory_id, memory_type))

    def list_memories(self, memory_type: MemoryType = MemoryType.STM) -> list[MemoryRecord]:
        """List memories from STM or LTM."""

        if memory_type == MemoryType.STM:
            return self.stm.list_memories()

        if memory_type == MemoryType.LTM:
            return self.ltm.list_memories()

        raise ValueError(f"Unsupported memory type: {memory_type}")

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent | None:
        if self.kernel is None:
            return None

        event = create_memory_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    def _get_memory_without_event(
        self,
        memory_id: str,
        memory_type: MemoryType,
    ) -> MemoryRecord | None:
        if memory_type == MemoryType.STM:
            return self.stm.get_memory(memory_id)

        if memory_type == MemoryType.LTM:
            return self.ltm.retrieve_memory(memory_id)

        raise ValueError(f"Unsupported memory type: {memory_type}")


def run_memory_demo(
    memory_manager: MemoryManager | None = None,
    output: OutputFunction = print,
) -> MemoryRecord | None:
    """Store and retrieve the Phase 3 demo memory."""

    manager = memory_manager or MemoryManager()
    record = manager.store_memory(
        "My name is Gurupavan",
        memory_type=MemoryType.LTM,
        source="demo",
        memory_id="demo-gurupavan",
    )
    retrieved = manager.retrieve_memory(record.id, memory_type=MemoryType.LTM)

    output(f"Stored: {record.content}")
    if retrieved is not None:
        output(f"Retrieved: {retrieved.content}")
    else:
        output("Retrieved: Not found")

    return retrieved
