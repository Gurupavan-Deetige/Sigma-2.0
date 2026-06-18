"""Tests for Sigma Memory integration with the Kernel event bus."""

from __future__ import annotations

from kernel import SigmaKernel
from memory import (
    MEMORY_DELETE,
    MEMORY_RETRIEVE,
    MEMORY_STORE,
    MEMORY_UPDATE,
    LongTermMemory,
    MemoryManager,
    MemoryType,
    ShortTermMemory,
)
from protocol import PROTOCOL_VERSION


def create_kernel_memory_manager(tmp_path) -> tuple[SigmaKernel, MemoryManager]:
    kernel = SigmaKernel()
    manager = MemoryManager(
        stm=ShortTermMemory(),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
        kernel=kernel,
    )
    return kernel, manager


def test_memory_store_publishes_protocol_event(tmp_path) -> None:
    kernel, manager = create_kernel_memory_manager(tmp_path)
    received_events: list[dict] = []
    kernel.event_bus.register_listener(MEMORY_STORE, received_events.append)

    record = manager.store_memory("Kernel event memory", memory_type=MemoryType.LTM)

    assert len(received_events) == 1
    assert received_events[0]["version"] == PROTOCOL_VERSION
    assert received_events[0]["event"] == MEMORY_STORE
    assert received_events[0]["payload"] == {
        "memory_id": record.id,
        "memory_type": "LTM",
    }


def test_memory_operations_publish_protocol_events(tmp_path) -> None:
    kernel, manager = create_kernel_memory_manager(tmp_path)
    received_event_names: list[str] = []

    for event_name in (MEMORY_STORE, MEMORY_RETRIEVE, MEMORY_UPDATE, MEMORY_DELETE):
        kernel.event_bus.register_listener(
            event_name,
            lambda event: received_event_names.append(event["event"]),
        )

    record = manager.store_memory("Full event flow", memory_type=MemoryType.LTM)
    manager.retrieve_memory(record.id, memory_type=MemoryType.LTM)
    manager.update_memory(record.id, memory_type=MemoryType.LTM, content="Updated flow")
    manager.delete_memory(record.id, memory_type=MemoryType.LTM)

    assert received_event_names == [
        MEMORY_STORE,
        MEMORY_RETRIEVE,
        MEMORY_UPDATE,
        MEMORY_DELETE,
    ]
