"""Learning manager for Sigma Learning System Phase 16."""

from __future__ import annotations

from typing import Any

from kernel.kernel import SigmaKernel
from knowledge import KnowledgeManager
from learning.experience_store import ExperienceRecord, ExperienceStore, FeedbackRecord
from learning.feedback_manager import FeedbackManager
from learning.habit_tracker import HabitTracker
from learning.learning_events import (
    LEARNING_COMPLETED,
    LEARNING_ERROR,
    LEARNING_EXPERIENCE_RECORDED,
    LEARNING_FEEDBACK_RECEIVED,
    LEARNING_HABIT_IDENTIFIED,
    LEARNING_PATTERN_DETECTED,
    LEARNING_PREFERENCE_STORED,
    LEARNING_STARTED,
    LEARNING_WORKFLOW_LEARNED,
    create_learning_event,
)
from learning.learning_result import LearningResult
from learning.pattern_detector import PatternDetector
from learning.preference_manager import PreferenceManager
from learning.workflow_learner import WorkflowLearner
from memory import MemoryManager, MemoryType
from monitoring import EventJournal, EventQuery
from protocol import ProtocolEvent

PREFERS_RELATION = "PREFERS"


class LearningManager:
    """Coordinate local experience, habit, preference, workflow, and feedback learning."""

    def __init__(
        self,
        store: ExperienceStore | None = None,
        pattern_detector: PatternDetector | None = None,
        habit_tracker: HabitTracker | None = None,
        preference_manager: PreferenceManager | None = None,
        workflow_learner: WorkflowLearner | None = None,
        feedback_manager: FeedbackManager | None = None,
        memory_manager: MemoryManager | None = None,
        knowledge_manager: KnowledgeManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.kernel = kernel or SigmaKernel()
        self.store = store or ExperienceStore()
        self.pattern_detector = pattern_detector or PatternDetector(store=self.store)
        self.habit_tracker = habit_tracker or HabitTracker(store=self.store)
        self.preference_manager = preference_manager or PreferenceManager(store=self.store)
        self.workflow_learner = workflow_learner or WorkflowLearner(store=self.store)
        self.feedback_manager = feedback_manager or FeedbackManager(store=self.store)
        self.memory_manager = memory_manager
        self.knowledge_manager = knowledge_manager

    def record_experience(
        self,
        action: str,
        result: str,
        success: bool = True,
        failure: str = "",
        source: str = "user",
        confidence: float = 1.0,
        context: dict[str, Any] | None = None,
    ) -> ExperienceRecord:
        """Record one experience for later learning."""

        self._publish(LEARNING_STARTED, {"operation": "record_experience"})
        try:
            record = self.store.record_experience(
                action=action,
                result=result,
                success=success,
                failure=failure,
                source=source,
                confidence=confidence,
                context=context or {},
            )
            self._publish(LEARNING_EXPERIENCE_RECORDED, record.to_dict())
            self._publish(LEARNING_COMPLETED, {"operation": "record_experience"})
            return record
        except Exception as exc:
            self._publish(LEARNING_ERROR, {"operation": "record_experience", "error": str(exc)})
            raise

    def analyze_experiences(self, source: str = "experience") -> list[LearningResult]:
        """Analyze stored experiences and persist learned results."""

        self._publish(LEARNING_STARTED, {"operation": "analyze_experiences"})
        try:
            experiences = self.store.list_experiences(limit=1000)
            results: list[LearningResult] = []

            pattern_results = self.pattern_detector.detect(experiences, source=source)
            results.extend(pattern_results)
            for result in pattern_results:
                self._publish(LEARNING_PATTERN_DETECTED, result.to_dict())

            habit_results = self.habit_tracker.identify(experiences, source=source)
            results.extend(habit_results)
            for result in habit_results:
                self._publish(LEARNING_HABIT_IDENTIFIED, result.to_dict())

            preference_results = self.preference_manager.learn_from_experiences(
                experiences,
                source=source,
            )
            results.extend(preference_results)
            for result in preference_results:
                self._publish(LEARNING_PREFERENCE_STORED, result.to_dict())

            workflow_results = self.workflow_learner.learn_from_experiences(
                experiences,
                source=source,
            )
            results.extend(workflow_results)
            for result in workflow_results:
                self._publish(LEARNING_WORKFLOW_LEARNED, result.to_dict())

            self._publish(
                LEARNING_COMPLETED,
                {"operation": "analyze_experiences", "result_count": len(results)},
            )
            return results
        except Exception as exc:
            self._publish(LEARNING_ERROR, {"operation": "analyze_experiences", "error": str(exc)})
            raise

    def store_preference(
        self,
        category: str,
        value: str,
        frequency: int = 1,
        confidence: float = 0.7,
        source: str = "user",
        remember: bool = False,
        store_knowledge: bool = False,
        subject: str = "User",
    ) -> LearningResult:
        """Store a preference and optionally promote it through existing managers."""

        self._publish(LEARNING_STARTED, {"operation": "store_preference"})
        try:
            result = self.preference_manager.store_preference(
                category=category,
                value=value,
                frequency=frequency,
                confidence=confidence,
                source=source,
            )
            if remember:
                self._store_preference_memory(category, value, confidence)
            if store_knowledge:
                self._store_preference_knowledge(subject, value, confidence)

            self._publish(LEARNING_PREFERENCE_STORED, result.to_dict())
            self._publish(LEARNING_COMPLETED, {"operation": "store_preference"})
            return result
        except Exception as exc:
            self._publish(LEARNING_ERROR, {"operation": "store_preference", "error": str(exc)})
            raise

    def record_feedback(
        self,
        target: str,
        feedback: str,
        source: str = "user",
    ) -> tuple[FeedbackRecord, LearningResult]:
        """Record explicit feedback."""

        self._publish(LEARNING_STARTED, {"operation": "record_feedback"})
        try:
            record, result = self.feedback_manager.record_feedback(
                target=target,
                feedback=feedback,
                source=source,
            )
            self._publish(LEARNING_FEEDBACK_RECEIVED, record.to_dict())
            self._publish(LEARNING_COMPLETED, {"operation": "record_feedback"})
            return record, result
        except Exception as exc:
            self._publish(LEARNING_ERROR, {"operation": "record_feedback", "error": str(exc)})
            raise

    def learn_workflow(
        self,
        name: str,
        steps: list[str],
        frequency: int = 1,
        confidence: float = 0.7,
        source: str = "user",
    ) -> LearningResult:
        """Store a reusable workflow."""

        self._publish(LEARNING_STARTED, {"operation": "learn_workflow"})
        try:
            result = self.workflow_learner.learn_workflow(
                name=name,
                steps=steps,
                frequency=frequency,
                confidence=confidence,
                source=source,
            )
            self._publish(LEARNING_WORKFLOW_LEARNED, result.to_dict())
            self._publish(LEARNING_COMPLETED, {"operation": "learn_workflow"})
            return result
        except Exception as exc:
            self._publish(LEARNING_ERROR, {"operation": "learn_workflow", "error": str(exc)})
            raise

    def learn_from_event_journal(
        self,
        event_journal: EventJournal,
        query: EventQuery | None = None,
    ) -> list[LearningResult]:
        """Convert historical event journal records into experiences and analyze them."""

        self._publish(LEARNING_STARTED, {"operation": "learn_from_event_journal"})
        try:
            records = event_journal.query_events(query)
            for record in reversed(records):
                action, result, success, context = _experience_from_event(record.to_dict())
                experience = self.store.record_experience(
                    action=action,
                    result=result,
                    success=success,
                    source="event_journal",
                    confidence=0.8,
                    context=context,
                    timestamp=record.timestamp,
                )
                self._publish(LEARNING_EXPERIENCE_RECORDED, experience.to_dict())

            results = self.analyze_experiences(source="event_journal")
            self._publish(
                LEARNING_COMPLETED,
                {
                    "operation": "learn_from_event_journal",
                    "event_count": len(records),
                    "result_count": len(results),
                },
            )
            return results
        except Exception as exc:
            self._publish(
                LEARNING_ERROR,
                {"operation": "learn_from_event_journal", "error": str(exc)},
            )
            raise

    def recommend_workflow(self, name: str) -> dict[str, Any] | None:
        """Return a learned workflow for planning reuse."""

        return self.workflow_learner.get_workflow(name)

    def recommend_preference(self, category: str) -> dict[str, Any] | None:
        """Return a learned preference for planning or response selection."""

        return self.preference_manager.get_preference(category)

    def _store_preference_memory(
        self,
        category: str,
        value: str,
        confidence: float,
    ) -> None:
        if self.memory_manager is None:
            return

        self.memory_manager.store_memory(
            f"User prefers {value} for {category}.",
            memory_type=MemoryType.LTM,
            source="learning",
            confidence=confidence,
        )

    def _store_preference_knowledge(
        self,
        subject: str,
        value: str,
        confidence: float,
    ) -> None:
        if self.knowledge_manager is None:
            return

        if self.knowledge_manager.get_entity(subject) is None:
            self.knowledge_manager.create_entity(subject)
        if self.knowledge_manager.get_entity(value) is None:
            self.knowledge_manager.create_entity(value)
        if not any(
            relationship.name == PREFERS_RELATION
            for relationship in self.knowledge_manager.list_relationships()
        ):
            self.knowledge_manager.create_relationship(
                PREFERS_RELATION,
                description="Learned user preference",
            )

        self.knowledge_manager.store_fact(
            subject,
            PREFERS_RELATION,
            value,
            confidence=confidence,
            source="learning",
        )

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_learning_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)


def _experience_from_event(record: dict[str, Any]) -> tuple[str, str, bool, dict[str, Any]]:
    payload = record.get("payload", {})
    if not isinstance(payload, dict):
        payload = {}

    event_name = str(record.get("event", "UNKNOWN_EVENT"))
    action_type = str(payload.get("action_type", event_name))
    target = payload.get("target")
    action = f"{action_type}: {target}" if isinstance(target, str) and target.strip() else action_type
    status = str(payload.get("status", record.get("status", "recorded"))).lower()
    success = status not in {"failed", "blocked", "error"}
    result = str(payload.get("message", payload.get("result", status)))
    context = {
        "event": event_name,
        "record_id": record.get("record_id"),
        "target": target,
        "status": status,
    }
    if isinstance(target, str) and target.strip():
        context["preference_category"] = action_type
        context["preference_value"] = target

    return action, result, success, context
