"""Memory record model for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class MemoryRecord:
    """A single memory stored by Sigma."""

    id: str
    content: str
    importance: int = 0
    confidence: float = 1.0
    source: str = "unknown"
    timestamp: str = field(default_factory=current_timestamp)
    last_accessed: str = field(default_factory=current_timestamp)

    @classmethod
    def create(
        cls,
        content: str,
        importance: int = 0,
        confidence: float = 1.0,
        source: str = "unknown",
        memory_id: str | None = None,
    ) -> "MemoryRecord":
        """Create a memory record with a generated ID when needed."""

        timestamp = current_timestamp()
        return cls(
            id=memory_id or str(uuid4()),
            content=content,
            importance=importance,
            confidence=confidence,
            source=source,
            timestamp=timestamp,
            last_accessed=timestamp,
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MemoryRecord":
        """Build a MemoryRecord from a dictionary."""

        return cls(
            id=str(data["id"]),
            content=str(data["content"]),
            importance=int(data["importance"]),
            confidence=float(data["confidence"]),
            source=str(data["source"]),
            timestamp=str(data["timestamp"]),
            last_accessed=str(data["last_accessed"]),
        )

    def touch(self) -> None:
        """Update last_accessed to the current timestamp."""

        self.last_accessed = current_timestamp()

    def to_dict(self) -> dict[str, str | int | float]:
        """Return the required dictionary representation."""

        return {
            "id": self.id,
            "content": self.content,
            "importance": self.importance,
            "confidence": self.confidence,
            "source": self.source,
            "timestamp": self.timestamp,
            "last_accessed": self.last_accessed,
        }
