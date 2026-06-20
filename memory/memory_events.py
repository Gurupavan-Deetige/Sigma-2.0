"""Sigma Protocol events for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from typing import Any

from memory.memory_types import MemoryType
from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

MEMORY_STORE = "MEMORY_STORE"
MEMORY_RETRIEVE = "MEMORY_RETRIEVE"
MEMORY_UPDATE = "MEMORY_UPDATE"
MEMORY_DELETE = "MEMORY_DELETE"
MEMORY_ARCHIVE = "MEMORY_ARCHIVE"
MEMORY_ARCHIVED = "MEMORY_ARCHIVED"
MEMORY_RESTORED = "MEMORY_RESTORED"
MEMORY_DECAY_APPLIED = "MEMORY_DECAY_APPLIED"

MEMORY_EVENTS: tuple[str, ...] = (
    MEMORY_STORE,
    MEMORY_RETRIEVE,
    MEMORY_UPDATE,
    MEMORY_DELETE,
    MEMORY_ARCHIVE,
    MEMORY_ARCHIVED,
    MEMORY_RESTORED,
    MEMORY_DECAY_APPLIED,
)


def create_memory_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "MemoryManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for a memory operation."""

    if event_name not in MEMORY_EVENTS:
        raise ValueError(f"Unknown memory event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )


def memory_payload(
    memory_id: str,
    memory_type: MemoryType,
    found: bool | None = None,
) -> dict[str, str | bool]:
    """Create the standard payload used by memory events."""

    payload: dict[str, str | bool] = {
        "memory_id": memory_id,
        "memory_type": memory_type.value,
    }

    if found is not None:
        payload["found"] = found

    return payload
