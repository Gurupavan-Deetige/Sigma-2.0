"""Inference engine for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from collections import defaultdict
from time import monotonic

from knowledge.fact import Fact
from knowledge.knowledge_manager import KnowledgeManager
from reasoning.cycle_detector import CycleDetector
from reasoning.inference_rule import (
    IS_A_RELATION,
    IS_A_TRANSITIVE_RULE,
    fact_statement,
)
from reasoning.reasoning_limits import ReasoningLimitError, ReasoningLimits
from reasoning.reasoning_result import REASONING_TRANSITIVE, ReasoningResult


class InferenceEngine:
    """Generate inferred facts from direct knowledge without storing them."""

    def __init__(
        self,
        knowledge_manager: KnowledgeManager,
        cycle_detector: CycleDetector | None = None,
        limits: ReasoningLimits | None = None,
    ) -> None:
        self.knowledge_manager = knowledge_manager
        self.cycle_detector = cycle_detector or CycleDetector()
        self.limits = limits or ReasoningLimits()

    def infer_all(self) -> list[ReasoningResult]:
        """Infer all supported conclusions from direct knowledge facts."""

        return self._infer(entity=None)

    def infer_entity(self, entity: str) -> list[ReasoningResult]:
        """Infer supported conclusions for one source entity."""

        if not entity.strip():
            raise ValueError("Entity must not be empty.")

        return self._infer(entity=entity)

    def _infer(self, entity: str | None) -> list[ReasoningResult]:
        started_at = monotonic()
        facts = self._reasoning_facts()
        self.cycle_detector.ensure_no_cycles(facts)

        facts_by_entity: dict[str, list[Fact]] = defaultdict(list)
        for fact in facts:
            facts_by_entity[fact.entity].append(fact)

        source_entities = [entity] if entity is not None else list(facts_by_entity)
        results: list[ReasoningResult] = []
        seen_conclusions: set[str] = set()

        for source_entity in source_entities:
            for first_fact in facts_by_entity.get(source_entity, []):
                self._walk(
                    origin=source_entity,
                    current_fact=first_fact,
                    facts_by_entity=facts_by_entity,
                    path=(first_fact,),
                    results=results,
                    seen_conclusions=seen_conclusions,
                    started_at=started_at,
                )

        return results

    def _walk(
        self,
        origin: str,
        current_fact: Fact,
        facts_by_entity: dict[str, list[Fact]],
        path: tuple[Fact, ...],
        results: list[ReasoningResult],
        seen_conclusions: set[str],
        started_at: float,
    ) -> None:
        self._check_limits(len(path), len(results), started_at)

        for next_fact in facts_by_entity.get(current_fact.target, []):
            self._check_limits(len(path), len(results), started_at)

            if len(path) == 1 and not IS_A_TRANSITIVE_RULE.applies_to(path[0], next_fact):
                continue

            new_path = (*path, next_fact)
            conclusion = f"{origin} {IS_A_RELATION} {next_fact.target}"

            if len(new_path) >= 2 and conclusion not in seen_conclusions:
                result = self._result_from_path(new_path, conclusion)
                results.append(result)
                seen_conclusions.add(conclusion)
                self._check_limits(len(new_path), len(results), started_at)

            if len(new_path) < self.limits.max_depth:
                self._walk(
                    origin=origin,
                    current_fact=next_fact,
                    facts_by_entity=facts_by_entity,
                    path=new_path,
                    results=results,
                    seen_conclusions=seen_conclusions,
                    started_at=started_at,
                )

    def _result_from_path(
        self,
        path: tuple[Fact, ...],
        conclusion: str,
    ) -> ReasoningResult:
        confidence = round(min(fact.confidence for fact in path) * 0.95, 2)
        chain = tuple(fact_statement(fact) for fact in path)

        return ReasoningResult(
            source_fact_1=chain[0],
            source_fact_2=chain[-1],
            conclusion=conclusion,
            confidence=confidence,
            reasoning_type=REASONING_TRANSITIVE,
            inference_chain=chain,
        )

    def _reasoning_facts(self) -> list[Fact]:
        return [
            fact
            for fact in self.knowledge_manager.get_facts(relation=IS_A_RELATION)
            if fact.validation_status != "conflict"
        ]

    def _check_limits(
        self,
        depth: int,
        inference_count: int,
        started_at: float,
    ) -> None:
        if depth > self.limits.max_depth:
            raise ReasoningLimitError(
                f"Reasoning depth limit reached: {depth} > {self.limits.max_depth}"
            )

        if inference_count > self.limits.max_inferences:
            raise ReasoningLimitError(
                "Reasoning inference limit reached: "
                f"{inference_count} > {self.limits.max_inferences}"
            )

        elapsed = monotonic() - started_at
        if elapsed > self.limits.max_reasoning_time_seconds:
            raise ReasoningLimitError(
                "Reasoning time limit reached: "
                f"{elapsed:.2f}s > {self.limits.max_reasoning_time_seconds:.2f}s"
            )
