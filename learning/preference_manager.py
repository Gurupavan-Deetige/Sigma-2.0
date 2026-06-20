"""Preference learning for Sigma Learning System Phase 16."""

from __future__ import annotations

from collections import Counter
from typing import Any

from learning.experience_store import ExperienceRecord, ExperienceStore
from learning.learning_result import LearningResult


class PreferenceManager:
    """Store and infer user preferences."""

    def __init__(self, store: ExperienceStore, min_frequency: int = 3) -> None:
        if min_frequency <= 1:
            raise ValueError("Preference min_frequency must be greater than one.")

        self.store = store
        self.min_frequency = min_frequency

    def store_preference(
        self,
        category: str,
        value: str,
        frequency: int = 1,
        confidence: float = 0.7,
        source: str = "user",
    ) -> LearningResult:
        """Store an explicit preference."""

        return self.store.store_preference(
            category=category,
            value=value,
            frequency=frequency,
            confidence=confidence,
            source=source,
        )

    def learn_from_experiences(
        self,
        experiences: list[ExperienceRecord],
        source: str = "experience",
    ) -> list[LearningResult]:
        """Infer preferences from repeated experience values."""

        keys = [_preference_key(record) for record in experiences]
        counts = Counter(key for key in keys if key is not None)
        results: list[LearningResult] = []
        for (category, value), frequency in sorted(counts.items()):
            if frequency < self.min_frequency:
                continue

            results.append(
                self.store.store_preference(
                    category=category,
                    value=value,
                    frequency=frequency,
                    confidence=min(1.0, 0.5 + (frequency * 0.1)),
                    source=source,
                )
            )

        return results

    def get_preference(self, category: str) -> dict[str, Any] | None:
        """Return the strongest stored preference for a category."""

        return self.store.get_preference(category)


def _preference_key(record: ExperienceRecord) -> tuple[str, str] | None:
    category = record.context.get("preference_category")
    value = record.context.get("preference_value")
    if isinstance(category, str) and category.strip() and isinstance(value, str) and value.strip():
        return category.strip(), value.strip()

    target = record.context.get("target")
    if isinstance(target, str) and target.strip():
        return record.action.strip(), target.strip()

    lower_action = record.action.lower()
    if lower_action.startswith("open "):
        return "application", record.action[5:].strip()

    return None
