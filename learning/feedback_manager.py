"""Feedback learning for Sigma Learning System Phase 16."""

from __future__ import annotations

from learning.experience_store import ExperienceStore, FeedbackRecord
from learning.learning_result import LearningResult

POSITIVE_WORDS = ("good", "great", "helpful", "correct", "right", "useful")
NEGATIVE_WORDS = ("bad", "wrong", "incorrect", "unhelpful", "poor", "not useful")


class FeedbackManager:
    """Store explicit feedback and convert it into learning signals."""

    def __init__(self, store: ExperienceStore) -> None:
        self.store = store

    def record_feedback(
        self,
        target: str,
        feedback: str,
        source: str = "user",
    ) -> tuple[FeedbackRecord, LearningResult]:
        """Persist feedback and return its learning result."""

        sentiment = classify_feedback(feedback)
        confidence_delta = 0.1 if sentiment == "positive" else -0.1
        if sentiment == "neutral":
            confidence_delta = 0.0

        record = self.store.store_feedback(
            FeedbackRecord(
                target=target,
                feedback=feedback,
                sentiment=sentiment,
                confidence_delta=confidence_delta,
                source=source,
            )
        )
        confidence = 0.5 + confidence_delta
        result = self.store.store_learning_result(
            LearningResult(
                pattern=f"Feedback: {target}",
                confidence=confidence,
                frequency=1,
                source=source,
                data=record.to_dict(),
            )
        )
        return record, result

    def feedback_confidence(self, target: str) -> float:
        """Return a confidence score adjusted by feedback for a target."""

        feedback = self.store.list_feedback(target=target)
        score = 0.5 + sum(item.confidence_delta for item in feedback)
        return min(1.0, max(0.0, score))


def classify_feedback(feedback: str) -> str:
    """Classify simple explicit feedback text."""

    if not isinstance(feedback, str) or not feedback.strip():
        raise ValueError("Feedback text must not be empty.")

    normalized = feedback.lower()
    if any(word in normalized for word in POSITIVE_WORDS):
        return "positive"
    if any(word in normalized for word in NEGATIVE_WORDS):
        return "negative"
    return "neutral"
