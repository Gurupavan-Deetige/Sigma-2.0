"""Sigma Protocol events for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from typing import Any

from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

KNOWLEDGE_ENTITY_CREATED = "KNOWLEDGE_ENTITY_CREATED"
KNOWLEDGE_RELATIONSHIP_CREATED = "KNOWLEDGE_RELATIONSHIP_CREATED"
KNOWLEDGE_FACT_STORED = "KNOWLEDGE_FACT_STORED"
KNOWLEDGE_FACT_UPDATED = "KNOWLEDGE_FACT_UPDATED"
KNOWLEDGE_FACT_DELETED = "KNOWLEDGE_FACT_DELETED"

KNOWLEDGE_EVENTS: tuple[str, ...] = (
    KNOWLEDGE_ENTITY_CREATED,
    KNOWLEDGE_RELATIONSHIP_CREATED,
    KNOWLEDGE_FACT_STORED,
    KNOWLEDGE_FACT_UPDATED,
    KNOWLEDGE_FACT_DELETED,
)


def create_knowledge_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "KnowledgeManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for a knowledge operation."""

    if event_name not in KNOWLEDGE_EVENTS:
        raise ValueError(f"Unknown knowledge event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )
