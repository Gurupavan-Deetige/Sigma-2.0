"""Central interface for Sigma Language Understanding Phase 6."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from kernel.kernel import SigmaKernel
from language.language_events import (
    LANGUAGE_ENTITY_EXTRACTED,
    LANGUAGE_INPUT_RECEIVED,
    LANGUAGE_INTENT_DETECTED,
    LANGUAGE_PROCESSING_COMPLETED,
    create_language_event,
)
from language.language_result import LanguageResult
from language.parser import LanguageParser
from language.tokenizer import tokenize
from protocol import ProtocolEvent

OutputFunction = Callable[[str], None]


class LanguageManager:
    """Tokenize, parse, and publish language understanding events."""

    def __init__(
        self,
        parser: LanguageParser | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.parser = parser or LanguageParser()
        self.kernel = kernel or SigmaKernel()
        self._results: list[LanguageResult] = []

    def process(self, source_text: str) -> LanguageResult:
        """Process user text into a structured language result."""

        tokens = tokenize(source_text)
        self._publish(
            LANGUAGE_INPUT_RECEIVED,
            {
                "source_text": source_text,
                "tokens": tokens,
            },
        )

        result = self.parser.parse(source_text)
        self._publish(
            LANGUAGE_INTENT_DETECTED,
            {
                "intent": result.intent,
                "confidence": result.confidence,
            },
        )

        for entity in result.entities:
            self._publish(
                LANGUAGE_ENTITY_EXTRACTED,
                {
                    "entity": entity,
                    "intent": result.intent,
                },
            )

        self._publish(LANGUAGE_PROCESSING_COMPLETED, result.to_dict())
        self._results.append(result)
        return result

    def list_results(self) -> list[LanguageResult]:
        """Return language results processed during this manager lifetime."""

        return list(self._results)

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_language_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)


def run_language_demo(
    language_manager: LanguageManager | None = None,
    output: OutputFunction = print,
) -> list[LanguageResult]:
    """Run the Phase 6 rule-based language understanding demo."""

    manager = language_manager or LanguageManager()
    demo_inputs = (
        "My name is Gurupavan",
        "Dog is an Animal",
        "What is my name?",
    )
    results = [manager.process(source_text) for source_text in demo_inputs]

    first, second, third = results
    output(f"Input: {first.source_text}")
    output(f"Intent: {first.intent}")
    output(f"Entity: {first.entities[0] if first.entities else ''}")

    output(f"Input: {second.source_text}")
    output(f"Intent: {second.intent}")
    output("Entities:")
    for entity in second.entities:
        output(entity)

    output(f"Input: {third.source_text}")
    output(f"Intent: {third.intent}")

    return results
