"""Archive storage for Sigma Memory Consolidation Phase 12."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from memory.memory_record import MemoryRecord, current_timestamp
from memory.memory_validator import validate_memory_id, validate_memory_record

DEFAULT_ARCHIVE_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sigma_archive.db"


class ArchiveManager:
    """Persist archived memories separately from active memory."""

    def __init__(self, db_path: str | Path = DEFAULT_ARCHIVE_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def archive_memory(self, record: MemoryRecord) -> MemoryRecord:
        """Store a memory in the archive."""

        validate_memory_record(record)
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO archived_memories (
                    id,
                    content,
                    importance,
                    confidence,
                    source,
                    timestamp,
                    last_accessed,
                    archived_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.id,
                    record.content,
                    record.importance,
                    record.confidence,
                    record.source,
                    record.timestamp,
                    record.last_accessed,
                    current_timestamp(),
                ),
            )

        return record

    def retrieve_memory(self, memory_id: str) -> MemoryRecord | None:
        """Retrieve an archived memory by ID."""

        validate_memory_id(memory_id)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM archived_memories WHERE id = ?",
                (memory_id,),
            ).fetchone()

        return self._row_to_record(row) if row is not None else None

    def delete_memory(self, memory_id: str) -> None:
        """Delete a memory from the archive."""

        validate_memory_id(memory_id)
        with self._connect() as connection:
            connection.execute("DELETE FROM archived_memories WHERE id = ?", (memory_id,))

    def list_memories(self) -> list[MemoryRecord]:
        """Return all archived memories."""

        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM archived_memories ORDER BY archived_at ASC"
            ).fetchall()

        return [self._row_to_record(row) for row in rows]

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS archived_memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    importance INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    last_accessed TEXT NOT NULL,
                    archived_at TEXT NOT NULL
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
