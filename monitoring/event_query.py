"""Event query model for Sigma Event Journal Phase 11."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EventQuery:
    """Filter used to query persisted Sigma events."""

    event_name: str | None = None
    source: str | None = None
    target: str | None = None
    status: str | None = None
    limit: int = 50

    def __post_init__(self) -> None:
        if self.limit <= 0:
            raise ValueError("Event query limit must be positive.")

    def to_dict(self) -> dict[str, str | int | None]:
        """Return a dictionary representation of the query."""

        return {
            "event_name": self.event_name,
            "source": self.source,
            "target": self.target,
            "status": self.status,
            "limit": self.limit,
        }
