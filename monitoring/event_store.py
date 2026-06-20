"""SQLite event store for Sigma Event Journal Phase 11."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

from monitoring.event_query import EventQuery

DEFAULT_EVENTS_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sigma_events.db"


@dataclass(frozen=True)
class EventRecord:
    """A persisted Sigma protocol event journal record."""

    timestamp: str
    source: str
    target: str
    event: str
    payload: dict[str, Any]
    status: str = "recorded"
    record_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        for field_name in ("timestamp", "source", "target", "event", "status", "record_id"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Event record {field_name} must not be empty.")

        if not isinstance(self.payload, dict):
            raise ValueError("Event record payload must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the event record."""

        return {
            "record_id": self.record_id,
            "timestamp": self.timestamp,
            "source": self.source,
            "target": self.target,
            "event": self.event,
            "payload": self.payload,
            "status": self.status,
        }


class EventStore:
    """Persist and query event journal records."""

    def __init__(self, db_path: str | Path = DEFAULT_EVENTS_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def store(self, record: EventRecord) -> EventRecord:
        """Persist an event record."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO event_journal (
                    record_id, timestamp, source, target, event, payload, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.record_id,
                    record.timestamp,
                    record.source,
                    record.target,
                    record.event,
                    _dumps(record.payload),
                    record.status,
                ),
            )

        return record

    def query(self, query: EventQuery) -> list[EventRecord]:
        """Query records using optional filters."""

        sql = "SELECT * FROM event_journal"
        filters: list[str] = []
        values: list[str | int] = []

        if query.event_name is not None:
            filters.append("event = ?")
            values.append(query.event_name)

        if query.source is not None:
            filters.append("source = ?")
            values.append(query.source)

        if query.target is not None:
            filters.append("target = ?")
            values.append(query.target)

        if query.status is not None:
            filters.append("status = ?")
            values.append(query.status)

        if filters:
            sql = f"{sql} WHERE {' AND '.join(filters)}"

        sql = f"{sql} ORDER BY timestamp DESC LIMIT ?"
        values.append(query.limit)

        with self._connect() as connection:
            rows = connection.execute(sql, values).fetchall()

        return [self._row_to_record(row) for row in rows]

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS event_journal (
                    record_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    source TEXT NOT NULL,
                    target TEXT NOT NULL,
                    event TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> EventRecord:
        return EventRecord(
            record_id=str(row["record_id"]),
            timestamp=str(row["timestamp"]),
            source=str(row["source"]),
            target=str(row["target"]),
            event=str(row["event"]),
            payload=_loads(str(row["payload"])),
            status=str(row["status"]),
        )


def _dumps(value: dict[str, Any]) -> str:
    return json.dumps(value, sort_keys=True)


def _loads(value: str) -> dict[str, Any]:
    data = json.loads(value)
    if not isinstance(data, dict):
        raise ValueError("Stored event payload must be a dictionary.")
    return data
