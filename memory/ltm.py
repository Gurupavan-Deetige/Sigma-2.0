"""Long-Term Memory SQLite storage for Sigma Memory Kit Phase 3."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from memory.memory_record import MemoryRecord, current_timestamp
from memory.memory_validator import validate_memory_id, validate_memory_record

DEFAULT_MEMORY_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sigma_memory.db"


class LongTermMemory:
    """Persistent SQLite storage for Sigma memories."""

    def __init__(self, db_path: str | Path = DEFAULT_MEMORY_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def store_memory(self, record: MemoryRecord) -> MemoryRecord:
        """Store a memory record in SQLite."""

        validate_memory_record(record)

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO memories (
                    id,
                    content,
                    importance,
                    confidence,
                    source,
                    timestamp,
                    last_accessed
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.id,
                    record.content,
                    record.importance,
                    record.confidence,
                    record.source,
                    record.timestamp,
                    record.last_accessed,
                ),
            )

        return record

    def retrieve_memory(self, memory_id: str) -> MemoryRecord | None:
        """Retrieve a memory by ID and update last_accessed."""

        validate_memory_id(memory_id)

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM memories WHERE id = ?",
                (memory_id,),
            ).fetchone()

            if row is None:
                return None

            record = self._row_to_record(row)
            record.last_accessed = current_timestamp()
            connection.execute(
                "UPDATE memories SET last_accessed = ? WHERE id = ?",
                (record.last_accessed, memory_id),
            )

        return record

    def update_memory(self, record: MemoryRecord) -> MemoryRecord:
        """Update an existing memory record."""

        validate_memory_record(record)

        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE memories
                SET content = ?,
                    importance = ?,
                    confidence = ?,
                    source = ?,
                    timestamp = ?,
                    last_accessed = ?
                WHERE id = ?
                """,
                (
                    record.content,
                    record.importance,
                    record.confidence,
                    record.source,
                    record.timestamp,
                    record.last_accessed,
                    record.id,
                ),
            )

        if cursor.rowcount == 0:
            raise KeyError(f"Memory '{record.id}' is not stored in LTM.")

        return record

    def delete_memory(self, memory_id: str) -> None:
        """Delete a memory by ID."""

        validate_memory_id(memory_id)

        with self._connect() as connection:
            connection.execute("DELETE FROM memories WHERE id = ?", (memory_id,))

    def list_memories(self) -> list[MemoryRecord]:
        """Return all stored memories ordered by timestamp."""

        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM memories ORDER BY timestamp ASC"
            ).fetchall()

        return [self._row_to_record(row) for row in rows]

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    importance INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    last_accessed TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> MemoryRecord:
        return MemoryRecord(
            id=str(row["id"]),
            content=str(row["content"]),
            importance=int(row["importance"]),
            confidence=float(row["confidence"]),
            source=str(row["source"]),
            timestamp=str(row["timestamp"]),
            last_accessed=str(row["last_accessed"]),
        )
