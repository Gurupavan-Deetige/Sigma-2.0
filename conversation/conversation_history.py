"""SQLite-backed conversation history for Sigma Conversation Layer Phase 8."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

from conversation.conversation_session import (
    SESSION_ACTIVE,
    SESSION_ENDED,
    ConversationSession,
    current_timestamp,
)

DEFAULT_CONVERSATION_DB_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "sigma_conversation.db"
)


@dataclass(frozen=True)
class ConversationMessage:
    """A single persisted conversation message."""

    id: str
    session_id: str
    timestamp: str
    speaker: str
    message: str
    context: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        session_id: str,
        speaker: str,
        message: str,
        context: dict[str, Any] | None = None,
        message_id: str | None = None,
    ) -> "ConversationMessage":
        """Create a conversation message with a generated ID when needed."""

        return cls(
            id=message_id or str(uuid4()),
            session_id=session_id,
            timestamp=current_timestamp(),
            speaker=speaker,
            message=message,
            context=context or {},
        )

    def __post_init__(self) -> None:
        _validate_non_empty("Conversation message ID", self.id)
        _validate_non_empty("Conversation session ID", self.session_id)
        _validate_non_empty("Conversation message timestamp", self.timestamp)
        _validate_non_empty("Conversation speaker", self.speaker)
        _validate_non_empty("Conversation message", self.message)

        if not isinstance(self.context, dict):
            raise ValueError("Conversation message context must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the message."""

        return {
            "id": self.id,
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "speaker": self.speaker,
            "message": self.message,
            "context": self.context,
        }


class ConversationHistory:
    """Persist conversation sessions and messages in SQLite."""

    def __init__(self, db_path: str | Path = DEFAULT_CONVERSATION_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def create_session(
        self,
        session_id: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> ConversationSession:
        """Create and persist a new active session."""

        session = ConversationSession.create(session_id=session_id, context=context)
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO conversation_sessions (
                    id, created_at, updated_at, state, summary, context
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session.id,
                    session.created_at,
                    session.updated_at,
                    session.state,
                    session.summary,
                    _dumps(session.context),
                ),
            )

        return session

    def get_session(self, session_id: str) -> ConversationSession | None:
        """Retrieve a session by ID."""

        _validate_non_empty("Conversation session ID", session_id)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM conversation_sessions WHERE id = ?",
                (session_id,),
            ).fetchone()

        return self._row_to_session(row) if row is not None else None

    def update_context(
        self,
        session_id: str,
        context: dict[str, Any],
        summary: str | None = None,
    ) -> ConversationSession:
        """Replace a session context and optionally update its summary."""

        session = self._require_session(session_id)
        session.context = dict(context)
        if summary is not None:
            session.summary = summary
        session.touch()

        with self._connect() as connection:
            connection.execute(
                """
                UPDATE conversation_sessions
                SET updated_at = ?, summary = ?, context = ?
                WHERE id = ?
                """,
                (
                    session.updated_at,
                    session.summary,
                    _dumps(session.context),
                    session.id,
                ),
            )

        return session

    def end_session(self, session_id: str) -> ConversationSession:
        """Mark a session as ended."""

        session = self._require_session(session_id)
        session.end()

        with self._connect() as connection:
            connection.execute(
                """
                UPDATE conversation_sessions
                SET updated_at = ?, state = ?
                WHERE id = ?
                """,
                (session.updated_at, SESSION_ENDED, session.id),
            )

        return session

    def add_message(
        self,
        session_id: str,
        speaker: str,
        message: str,
        context: dict[str, Any] | None = None,
        message_id: str | None = None,
    ) -> ConversationMessage:
        """Store a message in an active conversation session."""

        session = self._require_session(session_id)
        if session.state != SESSION_ACTIVE:
            raise ValueError(f"Conversation session '{session_id}' is not active.")

        record = ConversationMessage.create(
            session_id=session_id,
            speaker=speaker,
            message=message,
            context=context,
            message_id=message_id,
        )
        updated_at = current_timestamp()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO conversation_messages (
                    id, session_id, timestamp, speaker, message, context
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.id,
                    record.session_id,
                    record.timestamp,
                    record.speaker,
                    record.message,
                    _dumps(record.context),
                ),
            )
            connection.execute(
                "UPDATE conversation_sessions SET updated_at = ? WHERE id = ?",
                (updated_at, session_id),
            )

        return record

    def list_messages(self, session_id: str) -> list[ConversationMessage]:
        """Return all messages for a session in chronological order."""

        self._require_session(session_id)
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM conversation_messages
                WHERE session_id = ?
                ORDER BY timestamp ASC
                """,
                (session_id,),
            ).fetchall()

        return [self._row_to_message(row) for row in rows]

    def recent_messages(
        self,
        session_id: str,
        limit: int = 5,
    ) -> list[ConversationMessage]:
        """Return the most recent messages for a session in chronological order."""

        if limit <= 0:
            raise ValueError("Conversation recent message limit must be positive.")

        self._require_session(session_id)
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM conversation_messages
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()

        return list(reversed([self._row_to_message(row) for row in rows]))

    def context_window(
        self,
        session_id: str,
        limit: int = 6,
    ) -> list[dict[str, str]]:
        """Return a compact recent context window for prompting and retrieval."""

        return [
            {
                "speaker": message.speaker,
                "message": message.message,
                "timestamp": message.timestamp,
            }
            for message in self.recent_messages(session_id, limit=limit)
        ]

    def _require_session(self, session_id: str) -> ConversationSession:
        session = self.get_session(session_id)
        if session is None:
            raise KeyError(f"Conversation session '{session_id}' is not stored.")

        return session

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_sessions (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    state TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    context TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    speaker TEXT NOT NULL,
                    message TEXT NOT NULL,
                    context TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _row_to_session(row: sqlite3.Row) -> ConversationSession:
        return ConversationSession(
            id=str(row["id"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            state=str(row["state"]),
            summary=str(row["summary"]),
            context=_loads(str(row["context"])),
        )

    @staticmethod
    def _row_to_message(row: sqlite3.Row) -> ConversationMessage:
        return ConversationMessage(
            id=str(row["id"]),
            session_id=str(row["session_id"]),
            timestamp=str(row["timestamp"]),
            speaker=str(row["speaker"]),
            message=str(row["message"]),
            context=_loads(str(row["context"])),
        )


def _dumps(value: dict[str, Any]) -> str:
    return json.dumps(value, sort_keys=True)


def _loads(value: str) -> dict[str, Any]:
    data = json.loads(value)
    if not isinstance(data, dict):
        raise ValueError("Stored conversation context must be a dictionary.")
    return data


def _validate_non_empty(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")
