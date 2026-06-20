"""Workflow learning for Sigma Learning System Phase 16."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from learning.experience_store import ExperienceRecord, ExperienceStore
from learning.learning_result import LearningResult


class WorkflowLearner:
    """Store and infer repeatable multi-step workflows."""

    def __init__(self, store: ExperienceStore, min_occurrences: int = 2) -> None:
        if min_occurrences <= 1:
            raise ValueError("Workflow min_occurrences must be greater than one.")

        self.store = store
        self.min_occurrences = min_occurrences

    def learn_workflow(
        self,
        name: str,
        steps: list[str],
        frequency: int = 1,
        confidence: float = 0.7,
        source: str = "user",
    ) -> LearningResult:
        """Store an explicit workflow."""

        return self.store.store_workflow(
            name=name,
            steps=steps,
            frequency=frequency,
            confidence=confidence,
            source=source,
        )

    def learn_from_experiences(
        self,
        experiences: list[ExperienceRecord],
        source: str = "experience",
    ) -> list[LearningResult]:
        """Infer workflows from repeated named workflow runs."""

        runs: dict[str, dict[str, list[ExperienceRecord]]] = defaultdict(lambda: defaultdict(list))
        for record in experiences:
            workflow = record.context.get("workflow")
            run_id = record.context.get("workflow_run_id")
            if not isinstance(workflow, str) or not workflow.strip():
                continue
            if not isinstance(run_id, str) or not run_id.strip():
                run_id = "default"
            runs[workflow.strip()][run_id.strip()].append(record)

        results: list[LearningResult] = []
        for workflow, grouped_runs in sorted(runs.items()):
            if len(grouped_runs) < self.min_occurrences:
                continue

            ordered_runs = [
                sorted(records, key=lambda item: item.timestamp)
                for records in grouped_runs.values()
            ]
            first_steps = [record.action for record in ordered_runs[0]]
            if len(first_steps) < 2:
                continue

            results.append(
                self.store.store_workflow(
                    name=workflow,
                    steps=first_steps,
                    frequency=len(grouped_runs),
                    confidence=min(1.0, 0.6 + (len(grouped_runs) * 0.1)),
                    source=source,
                )
            )

        return results

    def get_workflow(self, name: str) -> dict[str, Any] | None:
        """Return a stored workflow for planning reuse."""

        return self.store.get_workflow(name)
