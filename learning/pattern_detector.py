"""Pattern detection for Sigma Learning System Phase 16."""

from __future__ import annotations

from collections import Counter

from learning.experience_store import ExperienceRecord, ExperienceStore
from learning.learning_result import LearningResult


class PatternDetector:
    """Detect repeated behavior from stored experiences."""

    def __init__(self, store: ExperienceStore | None = None, min_frequency: int = 3) -> None:
        if min_frequency <= 1:
            raise ValueError("Pattern min_frequency must be greater than one.")

        self.store = store
        self.min_frequency = min_frequency

    def detect(
        self,
        experiences: list[ExperienceRecord],
        source: str = "experience",
    ) -> list[LearningResult]:
        """Return repeated action patterns."""

        counts = Counter(record.action for record in experiences)
        results = [
            LearningResult(
                pattern=f"Repeated action: {action}",
                confidence=_confidence(count),
                frequency=count,
                source=source,
                data={"action": action},
            )
            for action, count in sorted(counts.items())
            if count >= self.min_frequency
        ]

        if self.store is not None:
            for result in results:
                self.store.store_pattern(result)

        return results


def _confidence(frequency: int) -> float:
    return min(1.0, 0.5 + (frequency * 0.1))
