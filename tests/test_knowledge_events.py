"""Tests for Sigma Knowledge protocol events."""

from __future__ import annotations

import pytest

from knowledge import (
    KNOWLEDGE_ENTITY_CREATED,
    KNOWLEDGE_EVENTS,
    KNOWLEDGE_FACT_DELETED,
    KNOWLEDGE_FACT_STORED,
    KNOWLEDGE_FACT_UPDATED,
    KNOWLEDGE_RELATIONSHIP_CREATED,
    create_knowledge_event,
)
from protocol import PROTOCOL_VERSION, validate_event


def test_knowledge_event_is_protocol_compliant() -> None:
    event = create_knowledge_event(
        KNOWLEDGE_FACT_STORED,
        payload={
            "fact_id": "fact-1",
            "entity": "Dog",
            "relation": "IS_A",
            "target": "Animal",
        },
    )

    assert event["version"] == PROTOCOL_VERSION
    assert event["event"] == KNOWLEDGE_FACT_STORED
    assert event["source"] == "KnowledgeManager"
    assert validate_event(event) is True


def test_knowledge_events_list_contains_required_events() -> None:
    assert set(KNOWLEDGE_EVENTS) == {
        KNOWLEDGE_ENTITY_CREATED,
        KNOWLEDGE_RELATIONSHIP_CREATED,
        KNOWLEDGE_FACT_STORED,
        KNOWLEDGE_FACT_UPDATED,
        KNOWLEDGE_FACT_DELETED,
    }


def test_knowledge_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown knowledge event"):
        create_knowledge_event("KNOWLEDGE_UNKNOWN", payload={})
