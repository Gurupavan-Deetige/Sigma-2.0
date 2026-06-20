"""Tests for Sigma Conversation history storage."""

from __future__ import annotations

from conversation import ConversationHistory, SESSION_ACTIVE, SESSION_ENDED


def test_conversation_history_persists_sessions_and_messages(tmp_path) -> None:
    db_path = tmp_path / "sigma_conversation.db"
    history = ConversationHistory(db_path)

    session = history.create_session(session_id="session-1", context={"project": "Sigma"})
    message = history.add_message(
        session.id,
        "user",
        "My project is Sigma",
        context=session.context,
    )

    reloaded_history = ConversationHistory(db_path)
    reloaded_session = reloaded_history.get_session("session-1")
    messages = reloaded_history.list_messages("session-1")

    assert reloaded_session is not None
    assert reloaded_session.state == SESSION_ACTIVE
    assert reloaded_session.context == {"project": "Sigma"}
    assert messages == [message]


def test_conversation_history_tracks_context_window_and_end_state(tmp_path) -> None:
    history = ConversationHistory(tmp_path / "sigma_conversation.db")
    session = history.create_session(session_id="session-2")
    history.add_message(session.id, "user", "First message")
    history.add_message(session.id, "sigma", "First response")
    history.add_message(session.id, "user", "Second message")

    window = history.context_window(session.id, limit=2)
    ended = history.end_session(session.id)

    assert [item["message"] for item in window] == ["First response", "Second message"]
    assert ended.state == SESSION_ENDED
