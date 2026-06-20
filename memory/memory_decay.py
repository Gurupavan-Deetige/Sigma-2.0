"""Memory decay rules for Sigma Memory Consolidation Phase 12."""

from __future__ import annotations

from datetime import datetime, timezone

from memory.memory_record import MemoryRecord

DEFAULT_ARCHIVE_IMPORTANCE_THRESHOLD = 3
DEFAULT_ARCHIVE_INACTIVE_DAYS = 30


def should_archive_memory(
    record: MemoryRecord,
    now: datetime | None = None,
    importance_threshold: int = DEFAULT_ARCHIVE_IMPORTANCE_THRESHOLD,
    inactive_days: int = DEFAULT_ARCHIVE_INACTIVE_DAYS,
) -> bool:
    """Return whether a memory should be archived by decay rules."""

    if inactive_days <= 0:
        raise ValueError("Inactive day threshold must be positive.")

    if importance_threshold < 0:
        raise ValueError("Importance threshold must not be negative.")

    resolved_now = now or datetime.now(timezone.utc)
    last_accessed = _parse_timestamp(record.last_accessed)
    inactive_for = resolved_now - last_accessed
    return record.importance < importance_threshold and inactive_for.days > inactive_days


def decay_score(record: MemoryRecord) -> int:
    """Return a simple decay score where lower importance decays sooner."""

    return max(0, DEFAULT_ARCHIVE_IMPORTANCE_THRESHOLD - record.importance)


def _parse_timestamp(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed
