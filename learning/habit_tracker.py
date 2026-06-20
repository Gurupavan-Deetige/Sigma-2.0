"""Habit tracking for Sigma Learning System Phase 16."""

from __future__ import annotations

from collections import Counter

from learning.experience_store import ExperienceRecord, ExperienceStore
from learning.learning_result import LearningResult


class HabitTracker:
    """Identify recurring habits from experience context."""

    def __init__(self, store: ExperienceStore | None = None, min_frequency: int = 3) -> None:
        if min_frequency <= 1:
            raise ValueError("Habit min_frequency must be greater than one.")

        self.store = store
        self.min_frequency = min_frequency

    def identify(
        self,
        experiences: list[ExperienceRecord],
        source: str = "experience",
    ) -> list[LearningResult]:
        """Return recurring habit results."""

        keys: list[tuple[str, str]] = []
        for record in experiences:
            habit = _habit_name(record)
            time = _habit_time(record)
            keys.append((habit, time))

        counts = Counter(keys)
        results: list[LearningResult] = []
        for (habit, time), frequency in sorted(counts.items()):
            if frequency < self.min_frequency:
                continue

            if self.store is None:
                results.append(
                    LearningResult(
                        pattern=f"Habit: {habit} at {time}",
                        confidence=min(1.0, 0.5 + (frequency * 0.1)),
                        frequency=frequency,
                        source=source,
                        data={"name": habit, "time": time},
                    )
                )
            else:
                results.append(
                    self.store.store_habit(
                        name=habit,
                        frequency=frequency,
                        time=time,
                        confidence=min(1.0, 0.5 + (frequency * 0.1)),
                        source=source,
                    )
                )

        return results


def _habit_name(record: ExperienceRecord) -> str:
    for key in ("habit", "activity"):
        value = record.context.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()

    return record.action


def _habit_time(record: ExperienceRecord) -> str:
    value = record.context.get("time")
    if isinstance(value, str) and value.strip():
        return value.strip()

    return record.timestamp[11:13] + ":00" if len(record.timestamp) >= 13 else "unknown"
