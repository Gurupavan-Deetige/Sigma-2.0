"""Central interface for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from kernel.kernel import SigmaKernel
from knowledge.knowledge_manager import KnowledgeManager
from reasoning.cycle_detector import CycleDetector, ReasoningCycleError
from reasoning.inference_engine import InferenceEngine
from reasoning.reasoning_events import (
    REASONING_COMPLETED,
    REASONING_CYCLE_DETECTED,
    REASONING_INFERENCE_CREATED,
    REASONING_LIMIT_REACHED,
    REASONING_STARTED,
    create_reasoning_event,
)
from reasoning.reasoning_limits import ReasoningLimitError, ReasoningLimits
from reasoning.reasoning_result import REASONING_TRANSITIVE, ReasoningResult
from protocol import ProtocolEvent

OutputFunction = Callable[[str], None]


class ReasoningManager:
    """Central interface for running and validating reasoning."""

    def __init__(
        self,
        knowledge_manager: KnowledgeManager,
        inference_engine: InferenceEngine | None = None,
        cycle_detector: CycleDetector | None = None,
        limits: ReasoningLimits | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.knowledge_manager = knowledge_manager
        self.cycle_detector = cycle_detector or CycleDetector()
        self.limits = limits or ReasoningLimits()
        self.inference_engine = inference_engine or InferenceEngine(
            knowledge_manager=knowledge_manager,
            cycle_detector=self.cycle_detector,
            limits=self.limits,
        )
        self.kernel = kernel or knowledge_manager.kernel
        self._inferences: list[ReasoningResult] = []

    def infer(self) -> list[ReasoningResult]:
        """Run reasoning across all direct knowledge facts."""

        return self._run_inference(entity=None)

    def infer_entity(self, entity: str) -> list[ReasoningResult]:
        """Run reasoning for one source entity."""

        return self._run_inference(entity=entity)

    def validate_reasoning(self, result: ReasoningResult) -> bool:
        """Validate a reasoning result produced by the engine."""

        if not isinstance(result, ReasoningResult):
            raise ValueError("Expected a ReasoningResult instance.")

        if result.reasoning_type != REASONING_TRANSITIVE:
            raise ValueError(f"Unsupported reasoning type: {result.reasoning_type}")

        if not result.inferred:
            raise ValueError("Reasoning results must be marked as inferred.")

        if len(result.inference_chain) < 2:
            raise ValueError("Reasoning result must include an inference chain.")

        return True

    def list_inferences(self) -> list[ReasoningResult]:
        """Return inferences generated during this manager lifetime."""

        return list(self._inferences)

    def _run_inference(self, entity: str | None) -> list[ReasoningResult]:
        self._publish(REASONING_STARTED, {"entity": entity or "ALL"})

        try:
            results = (
                self.inference_engine.infer_all()
                if entity is None
                else self.inference_engine.infer_entity(entity)
            )
        except ReasoningCycleError as exc:
            self._publish(REASONING_CYCLE_DETECTED, {"error": str(exc)})
            raise
        except ReasoningLimitError as exc:
            self._publish(REASONING_LIMIT_REACHED, {"error": str(exc)})
            raise

        for result in results:
            self.validate_reasoning(result)
            self._inferences.append(result)
            self._publish(REASONING_INFERENCE_CREATED, result.to_dict())

        self._publish(
            REASONING_COMPLETED,
            {
                "entity": entity or "ALL",
                "inference_count": len(results),
            },
        )
        return results

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_reasoning_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)


def run_reasoning_demo(
    knowledge_manager: KnowledgeManager | None = None,
    output: OutputFunction = print,
) -> list[ReasoningResult]:
    """Run the Phase 5 demo for Dog -> Animal -> LivingThing."""

    manager = knowledge_manager or KnowledgeManager()
    manager.create_entity("Dog", entity_type="animal", entity_id="demo-reasoning-dog")
    manager.create_entity("Animal", entity_type="category", entity_id="demo-reasoning-animal")
    manager.create_entity(
        "LivingThing",
        entity_type="category",
        entity_id="demo-reasoning-living-thing",
    )
    manager.create_relationship(
        "IS_A",
        description="Direct category relationship",
        relationship_id="demo-reasoning-is-a",
    )
    manager.store_fact(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        source="demo",
        fact_id="demo-reasoning-dog-is-a-animal",
    )
    manager.store_fact(
        "Animal",
        "IS_A",
        "LivingThing",
        confidence=0.95,
        source="demo",
        fact_id="demo-reasoning-animal-is-a-livingthing",
    )

    reasoning_manager = ReasoningManager(manager)
    results = reasoning_manager.infer_entity("Dog")

    for result in results:
        output("Source Facts:")
        for source_fact in result.inference_chain:
            output(f"- {source_fact}")
        output("Inference Chain:")
        output(" -> ".join(result.inference_chain))
        output(f"Final Conclusion: {result.conclusion}")

    return results
