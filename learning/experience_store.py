"""SQLite experience store for Sigma Learning System Phase 16."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

from learning.learning_result import LearningResult, current_timestamp

DEFAULT_LEARNING_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sigma_learning.db"


@dataclass(frozen=True)
class ExperienceRecord:
    """A local experience Sigma can learn from."""

    action: str
    result: str
    success: bool
    failure: str = ""
    source: str = "user"
    confidence: float = 1.0
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=current_timestamp)
    experience_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        _validate_text("Experience action", self.action)
        _validate_text("Experience result", self.result)
        _validate_text("Experience source", self.source)
        _validate_text("Experience timestamp", self.timestamp)
        _validate_text("Experience id", self.experience_id)

        if not isinstance(self.success, bool):
            raise ValueError("Experience success must be a boolean.")

        if not isinstance(self.failure, str):
            raise ValueError("Experience failure must be a string.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Experience confidence must be between 0.0 and 1.0.")

        if not isinstance(self.context, dict):
            raise ValueError("Experience context must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the experience."""

        return {
            "experience_id": self.experience_id,
            "timestamp": self.timestamp,
            "action": self.action,
            "result": self.result,
            "success": self.success,
            "failure": self.failure,
            "source": self.source,
            "confidence": self.confidence,
            "context": self.context,
        }


@dataclass(frozen=True)
class FeedbackRecord:
    """Explicit feedback stored for learning."""

    target: str
    feedback: str
    sentiment: str
    confidence_delta: float
    source: str = "user"
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=current_timestamp)
    feedback_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        _validate_text("Feedback target", self.target)
        _validate_text("Feedback text", self.feedback)
        _validate_text("Feedback sentiment", self.sentiment)
        _validate_text("Feedback source", self.source)
        _validate_text("Feedback timestamp", self.timestamp)
        _validate_text("Feedback id", self.feedback_id)

        if not -1.0 <= self.confidence_delta <= 1.0:
            raise ValueError("Feedback confidence_delta must be between -1.0 and 1.0.")

        if not isinstance(self.context, dict):
            raise ValueError("Feedback context must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the feedback."""

        return {
            "feedback_id": self.feedback_id,
            "target": self.target,
            "feedback": self.feedback,
            "sentiment": self.sentiment,
            "confidence_delta": self.confidence_delta,
            "source": self.source,
            "context": self.context,
            "timestamp": self.timestamp,
        }


class ExperienceStore:
    """Persist experiences, learned signals, and feedback in SQLite."""

    def __init__(self, db_path: str | Path = DEFAULT_LEARNING_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def record_experience(
        self,
        action: str,
        result: str,
        success: bool,
        failure: str = "",
        source: str = "user",
        confidence: float = 1.0,
        context: dict[str, Any] | None = None,
        timestamp: str | None = None,
        experience_id: str | None = None,
    ) -> ExperienceRecord:
        """Persist and return an experience record."""

        record = ExperienceRecord(
            action=action,
            result=result,
            success=success,
            failure=failure,
            source=source,
            confidence=confidence,
            context=context or {},
            timestamp=timestamp or current_timestamp(),
            experience_id=experience_id or str(uuid4()),
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO experiences (
                    experience_id, timestamp, action, result, success, failure,
                    source, confidence, context
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.experience_id,
                    record.timestamp,
                    record.action,
                    record.result,
                    int(record.success),
                    record.failure,
                    record.source,
                    record.confidence,
                    _dumps(record.context),
                ),
            )

        return record

    def list_experiences(
        self,
        action: str | None = None,
        source: str | None = None,
        success: bool | None = None,
        limit: int = 100,
    ) -> list[ExperienceRecord]:
        """Return stored experiences ordered by timestamp ascending."""

        if limit <= 0:
            raise ValueError("Experience list limit must be positive.")

        sql = "SELECT * FROM experiences"
        filters: list[str] = []
        values: list[str | int] = []

        if action is not None:
            filters.append("action = ?")
            values.append(action)
        if source is not None:
            filters.append("source = ?")
            values.append(source)
        if success is not None:
            filters.append("success = ?")
            values.append(int(success))

        if filters:
            sql = f"{sql} WHERE {' AND '.join(filters)}"

        sql = f"{sql} ORDER BY timestamp ASC LIMIT ?"
        values.append(limit)

        with self._connect() as connection:
            rows = connection.execute(sql, values).fetchall()

        return [self._row_to_experience(row) for row in rows]

    def store_learning_result(self, result: LearningResult) -> LearningResult:
        """Persist a generic learning result."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO learning_results (
                    result_id, pattern, confidence, frequency, source,
                    timestamp, status, data
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.result_id,
                    result.pattern,
                    result.confidence,
                    result.frequency,
                    result.source,
                    result.timestamp,
                    result.status,
                    _dumps(result.data),
                ),
            )

        return result

    def list_learning_results(self, limit: int = 100) -> list[LearningResult]:
        """Return stored learning results."""

        if limit <= 0:
            raise ValueError("Learning result list limit must be positive.")

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM learning_results
                ORDER BY timestamp ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [self._row_to_learning_result(row) for row in rows]

    def store_pattern(self, result: LearningResult) -> LearningResult:
        """Persist a detected pattern and its generic result."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO patterns (
                    result_id, pattern, frequency, confidence, source, timestamp, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.result_id,
                    result.pattern,
                    result.frequency,
                    result.confidence,
                    result.source,
                    result.timestamp,
                    result.status,
                ),
            )

        return self.store_learning_result(result)

    def store_habit(
        self,
        name: str,
        frequency: int,
        time: str,
        confidence: float,
        source: str,
    ) -> LearningResult:
        """Persist a habit and return the learning result."""

        result = LearningResult(
            pattern=f"Habit: {name} at {time}",
            confidence=confidence,
            frequency=frequency,
            source=source,
            data={"name": name, "time": time},
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO habits (
                    result_id, name, frequency, time, confidence, source, timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.result_id,
                    name,
                    frequency,
                    time,
                    confidence,
                    source,
                    result.timestamp,
                ),
            )

        return self.store_learning_result(result)

    def store_preference(
        self,
        category: str,
        value: str,
        frequency: int,
        confidence: float,
        source: str,
        last_used: str | None = None,
    ) -> LearningResult:
        """Persist a preference and return the learning result."""

        _validate_text("Preference category", category)
        _validate_text("Preference value", value)
        last_used_value = last_used or current_timestamp()
        result = LearningResult(
            pattern=f"Preference: {category} -> {value}",
            confidence=confidence,
            frequency=frequency,
            source=source,
            data={"category": category, "value": value, "last_used": last_used_value},
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO preferences (
                    category, value, frequency, confidence, last_used, source
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    category,
                    value,
                    frequency,
                    confidence,
                    last_used_value,
                    source,
                ),
            )

        return self.store_learning_result(result)

    def get_preference(self, category: str) -> dict[str, Any] | None:
        """Return the strongest preference for a category."""

        _validate_text("Preference category", category)
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM preferences
                WHERE category = ?
                ORDER BY confidence DESC, frequency DESC, last_used DESC
                LIMIT 1
                """,
                (category,),
            ).fetchone()

        if row is None:
            return None

        return {
            "category": str(row["category"]),
            "value": str(row["value"]),
            "frequency": int(row["frequency"]),
            "confidence": float(row["confidence"]),
            "last_used": str(row["last_used"]),
            "source": str(row["source"]),
        }

    def store_workflow(
        self,
        name: str,
        steps: list[str],
        frequency: int,
        confidence: float,
        source: str,
        status: str = "active",
        last_used: str | None = None,
    ) -> LearningResult:
        """Persist a workflow and return the learning result."""

        _validate_text("Workflow name", name)
        if not steps or not all(isinstance(step, str) and step.strip() for step in steps):
            raise ValueError("Workflow steps must be non-empty strings.")

        last_used_value = last_used or current_timestamp()
        result = LearningResult(
            pattern=f"Workflow: {name}",
            confidence=confidence,
            frequency=frequency,
            source=source,
            status=status,
            data={"name": name, "steps": steps, "last_used": last_used_value},
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO workflows (
                    name, steps, frequency, confidence, source, last_used, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    _dumps({"steps": steps}),
                    frequency,
                    confidence,
                    source,
                    last_used_value,
                    status,
                ),
            )

        return self.store_learning_result(result)

    def get_workflow(self, name: str) -> dict[str, Any] | None:
        """Return a workflow by name."""

        _validate_text("Workflow name", name)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM workflows WHERE name = ? LIMIT 1",
                (name,),
            ).fetchone()

        if row is None:
            return None

        steps_payload = _loads(str(row["steps"]))
        steps = steps_payload.get("steps", [])
        if not isinstance(steps, list):
            raise ValueError("Stored workflow steps must be a list.")

        return {
            "name": str(row["name"]),
            "steps": [str(step) for step in steps],
            "frequency": int(row["frequency"]),
            "confidence": float(row["confidence"]),
            "source": str(row["source"]),
            "last_used": str(row["last_used"]),
            "status": str(row["status"]),
        }

    def store_feedback(self, feedback: FeedbackRecord) -> FeedbackRecord:
        """Persist explicit feedback."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO feedback (
                    feedback_id, target, feedback, sentiment, confidence_delta,
                    source, timestamp, context
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    feedback.feedback_id,
                    feedback.target,
                    feedback.feedback,
                    feedback.sentiment,
                    feedback.confidence_delta,
                    feedback.source,
                    feedback.timestamp,
                    _dumps(feedback.context),
                ),
            )

        return feedback

    def list_feedback(self, target: str | None = None) -> list[FeedbackRecord]:
        """Return stored feedback."""

        sql = "SELECT * FROM feedback"
        values: list[str] = []
        if target is not None:
            sql = f"{sql} WHERE target = ?"
            values.append(target)
        sql = f"{sql} ORDER BY timestamp ASC"

        with self._connect() as connection:
            rows = connection.execute(sql, values).fetchall()

        return [self._row_to_feedback(row) for row in rows]

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS experiences (
                    experience_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    action TEXT NOT NULL,
                    result TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    failure TEXT NOT NULL,
                    source TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    context TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS patterns (
                    result_id TEXT PRIMARY KEY,
                    pattern TEXT NOT NULL,
                    frequency INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS habits (
                    result_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    frequency INTEGER NOT NULL,
                    time TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS preferences (
                    category TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    frequency INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    last_used TEXT NOT NULL,
                    source TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS workflows (
                    name TEXT PRIMARY KEY,
                    steps TEXT NOT NULL,
                    frequency INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    source TEXT NOT NULL,
                    last_used TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    feedback_id TEXT PRIMARY KEY,
                    target TEXT NOT NULL,
                    feedback TEXT NOT NULL,
                    sentiment TEXT NOT NULL,
                    confidence_delta REAL NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    context TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS learning_results (
                    result_id TEXT PRIMARY KEY,
                    pattern TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    frequency INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    status TEXT NOT NULL,
                    data TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _row_to_experience(row: sqlite3.Row) -> ExperienceRecord:
        return ExperienceRecord(
            experience_id=str(row["experience_id"]),
            timestamp=str(row["timestamp"]),
            action=str(row["action"]),
            result=str(row["result"]),
            success=bool(row["success"]),
            failure=str(row["failure"]),
            source=str(row["source"]),
            confidence=float(row["confidence"]),
            context=_loads(str(row["context"])),
        )

    @staticmethod
    def _row_to_learning_result(row: sqlite3.Row) -> LearningResult:
        return LearningResult(
            result_id=str(row["result_id"]),
            pattern=str(row["pattern"]),
            confidence=float(row["confidence"]),
            frequency=int(row["frequency"]),
            source=str(row["source"]),
            timestamp=str(row["timestamp"]),
            status=str(row["status"]),
            data=_loads(str(row["data"])),
        )

    @staticmethod
    def _row_to_feedback(row: sqlite3.Row) -> FeedbackRecord:
        return FeedbackRecord(
            feedback_id=str(row["feedback_id"]),
            target=str(row["target"]),
            feedback=str(row["feedback"]),
            sentiment=str(row["sentiment"]),
            confidence_delta=float(row["confidence_delta"]),
            source=str(row["source"]),
            timestamp=str(row["timestamp"]),
            context=_loads(str(row["context"])),
        )


def _dumps(value: dict[str, Any]) -> str:
    return json.dumps(value, sort_keys=True)


def _loads(value: str) -> dict[str, Any]:
    data = json.loads(value)
    if not isinstance(data, dict):
        raise ValueError("Stored learning JSON must be a dictionary.")
    return data


def _validate_text(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")
