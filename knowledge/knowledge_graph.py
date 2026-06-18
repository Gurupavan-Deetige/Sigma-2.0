"""SQLite-backed knowledge graph for Sigma Knowledge System Phase 4."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from knowledge.entity import Entity
from knowledge.fact import Fact
from knowledge.relationship import Relationship

DEFAULT_KNOWLEDGE_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sigma_knowledge.db"


class KnowledgeGraph:
    """Store and retrieve direct entities, relationships, and facts."""

    def __init__(self, db_path: str | Path = DEFAULT_KNOWLEDGE_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def add_entity(self, entity: Entity) -> Entity:
        """Add or replace an entity."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO entities (id, name, type, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (entity.id, entity.name, entity.type, entity.created_at),
            )

        return entity

    def add_relationship(self, relationship: Relationship) -> Relationship:
        """Add or replace a relationship type."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO relationships (id, name, description)
                VALUES (?, ?, ?)
                """,
                (relationship.id, relationship.name, relationship.description),
            )

        return relationship

    def add_fact(self, fact: Fact) -> Fact:
        """Add or replace a direct fact."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO facts (
                    id,
                    entity,
                    relation,
                    target,
                    confidence,
                    source,
                    timestamp,
                    validation_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fact.id,
                    fact.entity,
                    fact.relation,
                    fact.target,
                    fact.confidence,
                    fact.source,
                    fact.timestamp,
                    fact.validation_status,
                ),
            )

        return fact

    def retrieve_entity(self, identifier: str) -> Entity | None:
        """Retrieve an entity by ID or name."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM entities WHERE id = ? OR name = ?",
                (identifier, identifier),
            ).fetchone()

        return self._row_to_entity(row) if row is not None else None

    def retrieve_relationship(self, identifier: str) -> Relationship | None:
        """Retrieve a relationship by ID or name."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM relationships WHERE id = ? OR name = ?",
                (identifier, identifier),
            ).fetchone()

        return self._row_to_relationship(row) if row is not None else None

    def retrieve_fact(self, fact_id: str) -> Fact | None:
        """Retrieve a fact by ID."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM facts WHERE id = ?",
                (fact_id,),
            ).fetchone()

        return self._row_to_fact(row) if row is not None else None

    def retrieve_facts(
        self,
        entity: str | None = None,
        relation: str | None = None,
        target: str | None = None,
    ) -> list[Fact]:
        """Retrieve facts using direct field filters only."""

        query = "SELECT * FROM facts"
        filters: list[str] = []
        values: list[str] = []

        if entity is not None:
            filters.append("entity = ?")
            values.append(entity)

        if relation is not None:
            filters.append("relation = ?")
            values.append(relation)

        if target is not None:
            filters.append("target = ?")
            values.append(target)

        if filters:
            query = f"{query} WHERE {' AND '.join(filters)}"

        query = f"{query} ORDER BY timestamp ASC"

        with self._connect() as connection:
            rows = connection.execute(query, values).fetchall()

        return [self._row_to_fact(row) for row in rows]

    def list_relationships(self) -> list[Relationship]:
        """Return all relationship types."""

        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM relationships ORDER BY name ASC"
            ).fetchall()

        return [self._row_to_relationship(row) for row in rows]

    def update_fact(self, fact: Fact) -> Fact:
        """Update an existing fact."""

        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE facts
                SET entity = ?,
                    relation = ?,
                    target = ?,
                    confidence = ?,
                    source = ?,
                    timestamp = ?,
                    validation_status = ?
                WHERE id = ?
                """,
                (
                    fact.entity,
                    fact.relation,
                    fact.target,
                    fact.confidence,
                    fact.source,
                    fact.timestamp,
                    fact.validation_status,
                    fact.id,
                ),
            )

        if cursor.rowcount == 0:
            raise KeyError(f"Fact '{fact.id}' is not stored.")

        return fact

    def update_fact_validation_status(self, fact_id: str, validation_status: str) -> None:
        """Update only a fact validation status."""

        with self._connect() as connection:
            connection.execute(
                "UPDATE facts SET validation_status = ? WHERE id = ?",
                (validation_status, fact_id),
            )

    def delete_fact(self, fact_id: str) -> None:
        """Delete a fact by ID."""

        with self._connect() as connection:
            connection.execute("DELETE FROM facts WHERE id = ?", (fact_id,))

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS entities (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    type TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS relationships (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS facts (
                    id TEXT PRIMARY KEY,
                    entity TEXT NOT NULL,
                    relation TEXT NOT NULL,
                    target TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    validation_status TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Entity:
        return Entity(
            id=str(row["id"]),
            name=str(row["name"]),
            type=str(row["type"]),
            created_at=str(row["created_at"]),
        )

    @staticmethod
    def _row_to_relationship(row: sqlite3.Row) -> Relationship:
        return Relationship(
            id=str(row["id"]),
            name=str(row["name"]),
            description=str(row["description"]),
        )

    @staticmethod
    def _row_to_fact(row: sqlite3.Row) -> Fact:
        return Fact(
            id=str(row["id"]),
            entity=str(row["entity"]),
            relation=str(row["relation"]),
            target=str(row["target"]),
            confidence=float(row["confidence"]),
            source=str(row["source"]),
            timestamp=str(row["timestamp"]),
            validation_status=str(row["validation_status"]),
        )
