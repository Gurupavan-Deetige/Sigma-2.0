"""Tests for Sigma Entity Resolution."""

from __future__ import annotations

import pytest

from conversation import ConversationHistory, ConversationManager
from entity_resolution import (
    ENTITY_NOT_FOUND,
    ENTITY_RESOLVE_REQUESTED,
    ENTITY_RESOLVED,
    EntityBuffer,
    EntityResolutionManager,
    EntityResolver,
    create_entity_resolution_event,
)
from kernel import SigmaKernel
from protocol import PROTOCOL_VERSION, validate_event


def test_entity_resolver_resolves_pronoun_from_buffer() -> None:
    buffer = EntityBuffer()
    resolver = EntityResolver(buffer=buffer)
    resolver.remember_entity("VLSI project", entity_type="project", source="test")

    result = resolver.resolve("it")

    assert result.resolved is True
    assert result.resolved_entity == "VLSI project"
    assert result.source == "entity_buffer"


def test_entity_resolver_resolves_that_project_from_conversation(tmp_path) -> None:
    conversation_manager = ConversationManager(
        history=ConversationHistory(tmp_path / "sigma_conversation.db")
    )
    session = conversation_manager.start_session(session_id="entity-session")
    conversation_manager.process_user_message(session.id, "My project is Sigma")
    resolver = EntityResolver(conversation_manager=conversation_manager)

    result = resolver.resolve("that project", session_id=session.id)

    assert result.resolved_entity == "Sigma"
    assert result.source == "conversation"


def test_entity_resolution_manager_publishes_events() -> None:
    kernel = SigmaKernel()
    manager = EntityResolutionManager(kernel=kernel)
    manager.remember_entity("VLSI project", entity_type="project")
    received_events: list[dict] = []

    for event_name in (ENTITY_RESOLVE_REQUESTED, ENTITY_RESOLVED, ENTITY_NOT_FOUND):
        kernel.event_bus.register_listener(event_name, received_events.append)

    result = manager.resolve("it")

    assert result.resolved_entity == "VLSI project"
    assert [event["event"] for event in received_events] == [
        ENTITY_RESOLVE_REQUESTED,
        ENTITY_RESOLVED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_entity_resolution_event_helper_is_protocol_compliant() -> None:
    event = create_entity_resolution_event(
        ENTITY_NOT_FOUND,
        payload={"reference": "it"},
    )

    assert validate_event(event) is True


def test_entity_resolution_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown entity resolution event"):
        create_entity_resolution_event("ENTITY_UNKNOWN", payload={})
