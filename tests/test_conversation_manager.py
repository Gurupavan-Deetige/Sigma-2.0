"""Tests for Sigma Conversation Manager."""

from __future__ import annotations

import pytest

from conversation import (
    CONVERSATION_CONTEXT_UPDATED,
    CONVERSATION_ENDED,
    CONVERSATION_EVENTS,
    CONVERSATION_MESSAGE_ADDED,
    CONVERSATION_STARTED,
    ConversationHistory,
    ConversationManager,
    create_conversation_event,
)
from kernel import SigmaKernel
from protocol import PROTOCOL_VERSION, validate_event


def test_conversation_manager_answers_from_context(tmp_path) -> None:
    manager = ConversationManager(
        history=ConversationHistory(tmp_path / "sigma_conversation.db")
    )
    session = manager.start_session(session_id="context-demo")

    stored = manager.process_user_message(session.id, "My project is Sigma")
    retrieved = manager.process_user_message(
        session.id,
        "What project am I working on?",
    )

    assert stored.response_text == "I have noted that your project is Sigma."
    assert retrieved.response_text == "You are working on Sigma."
    assert retrieved.context["project"] == "Sigma"
    assert manager.get_summary(session.id) == "User is working on Sigma."


def test_conversation_manager_publishes_protocol_events(tmp_path) -> None:
    kernel = SigmaKernel()
    manager = ConversationManager(
        history=ConversationHistory(tmp_path / "sigma_conversation.db"),
        kernel=kernel,
    )
    received_events: list[dict] = []

    for event_name in (
        CONVERSATION_STARTED,
        CONVERSATION_MESSAGE_ADDED,
        CONVERSATION_CONTEXT_UPDATED,
        CONVERSATION_ENDED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    session = manager.start_session(session_id="event-demo")
    manager.process_user_message(session.id, "My project is Sigma")
    manager.end_session(session.id)

    assert [event["event"] for event in received_events] == [
        CONVERSATION_STARTED,
        CONVERSATION_MESSAGE_ADDED,
        CONVERSATION_CONTEXT_UPDATED,
        CONVERSATION_MESSAGE_ADDED,
        CONVERSATION_ENDED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_conversation_event_helpers_are_protocol_compliant() -> None:
    event = create_conversation_event(
        CONVERSATION_STARTED,
        payload={"session_id": "session-1"},
    )

    assert validate_event(event) is True
    assert set(CONVERSATION_EVENTS) == {
        CONVERSATION_STARTED,
        CONVERSATION_MESSAGE_ADDED,
        CONVERSATION_CONTEXT_UPDATED,
        CONVERSATION_ENDED,
    }


def test_conversation_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown conversation event"):
        create_conversation_event("CONVERSATION_UNKNOWN", payload={})
