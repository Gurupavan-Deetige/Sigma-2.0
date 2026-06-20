"""End-to-end text interaction pipeline for Sigma Response System Phase 7."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from kernel.kernel import SigmaKernel
from knowledge import Fact, KnowledgeManager
from language import (
    REASON,
    RETRIEVE_KNOWLEDGE,
    RETRIEVE_MEMORY,
    STORE_KNOWLEDGE,
    STORE_MEMORY,
    UNKNOWN,
    LanguageManager,
    LanguageResult,
)
from memory import MemoryManager, MemoryRecord, MemoryType
from protocol import ProtocolEvent
from reasoning import IS_A_RELATION, ReasoningManager
from response.response_events import (
    RESPONSE_CONTEXT_SELECTED,
    RESPONSE_GENERATED,
    RESPONSE_REQUEST_RECEIVED,
    create_response_event,
)
from response.response_result import ResponseResult

OutputFunction = Callable[[str], None]

NAME_MEMORY_PATTERN = re.compile(r"\bmy\s+name\s+is\s+(.+)$", re.IGNORECASE)


class ResponseManager:
    """Coordinate language, memory, knowledge, reasoning, and final responses."""

    def __init__(
        self,
        language_manager: LanguageManager | None = None,
        memory_manager: MemoryManager | None = None,
        knowledge_manager: KnowledgeManager | None = None,
        reasoning_manager: ReasoningManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.kernel = kernel or SigmaKernel()
        self.language_manager = language_manager or LanguageManager(kernel=self.kernel)
        self.memory_manager = memory_manager or MemoryManager(kernel=self.kernel)
        self.knowledge_manager = knowledge_manager or KnowledgeManager(kernel=self.kernel)
        self.reasoning_manager = reasoning_manager or ReasoningManager(
            self.knowledge_manager,
            kernel=self.kernel,
        )
        self._responses: list[ResponseResult] = []

    def respond(self, source_text: str) -> ResponseResult:
        """Process one user text input and return Sigma's response."""

        if not isinstance(source_text, str):
            raise ValueError("Source text must be a string.")

        self._publish(RESPONSE_REQUEST_RECEIVED, {"source_text": source_text})
        language_result = self.language_manager.process(source_text)
        self._publish(
            RESPONSE_CONTEXT_SELECTED,
            {
                "intent": language_result.intent,
                "entities": language_result.entities,
            },
        )

        result = self._handle_language_result(language_result)
        self._responses.append(result)
        self._publish(RESPONSE_GENERATED, result.to_dict())
        return result

    def list_responses(self) -> list[ResponseResult]:
        """Return responses generated during this manager lifetime."""

        return list(self._responses)

    def _handle_language_result(self, language_result: LanguageResult) -> ResponseResult:
        if language_result.intent == STORE_MEMORY:
            return self._store_memory_response(language_result)

        if language_result.intent == RETRIEVE_MEMORY:
            return self._retrieve_memory_response(language_result)

        if language_result.intent == STORE_KNOWLEDGE:
            return self._store_knowledge_response(language_result)

        if language_result.intent == RETRIEVE_KNOWLEDGE:
            return self._retrieve_knowledge_response(language_result)

        if language_result.intent == REASON:
            return self._reason_response(language_result)

        return self._unknown_response(language_result)

    def _store_memory_response(self, language_result: LanguageResult) -> ResponseResult:
        record = self.memory_manager.store_memory(
            language_result.source_text,
            memory_type=MemoryType.LTM,
            source="user",
            confidence=language_result.confidence or 1.0,
        )
        entity = language_result.entities[0] if language_result.entities else ""
        response_text = (
            f"I have stored your name as {entity}."
            if entity
            else "I have stored that memory."
        )

        return ResponseResult(
            request_text=language_result.source_text,
            intent=language_result.intent,
            response_text=response_text,
            confidence=language_result.confidence,
            data={
                "memory_id": record.id,
                "memory_type": MemoryType.LTM.value,
                "entity": entity,
            },
        )

    def _retrieve_memory_response(self, language_result: LanguageResult) -> ResponseResult:
        name_memory = self._find_latest_name_memory()
        if name_memory is None:
            return ResponseResult(
                request_text=language_result.source_text,
                intent=language_result.intent,
                response_text="I do not have your name stored yet.",
                success=False,
                confidence=language_result.confidence,
            )

        record, memory_type, name = name_memory
        self.memory_manager.retrieve_memory(record.id, memory_type=memory_type)

        return ResponseResult(
            request_text=language_result.source_text,
            intent=language_result.intent,
            response_text=f"Your name is {name}.",
            confidence=language_result.confidence,
            data={
                "memory_id": record.id,
                "memory_type": memory_type.value,
                "entity": name,
            },
        )

    def _store_knowledge_response(self, language_result: LanguageResult) -> ResponseResult:
        if len(language_result.entities) < 2:
            return ResponseResult(
                request_text=language_result.source_text,
                intent=language_result.intent,
                response_text="I could not find enough knowledge to store.",
                success=False,
                confidence=language_result.confidence,
            )

        entity, target = language_result.entities[0], language_result.entities[1]
        self._ensure_entity(entity)
        self._ensure_entity(target)
        self._ensure_is_a_relationship()
        fact = self.knowledge_manager.store_fact(
            entity,
            IS_A_RELATION,
            target,
            confidence=language_result.confidence,
            source="user",
        )

        return ResponseResult(
            request_text=language_result.source_text,
            intent=language_result.intent,
            response_text=f"I have stored that {self._format_fact(fact)}.",
            confidence=language_result.confidence,
            data={"fact_id": fact.id, "fact": fact.to_dict()},
        )

    def _retrieve_knowledge_response(self, language_result: LanguageResult) -> ResponseResult:
        entity = language_result.entities[0] if language_result.entities else ""
        facts = self.knowledge_manager.get_facts(entity=entity) if entity else []

        if not facts:
            response_text = (
                f"I do not have stored knowledge about {entity}."
                if entity
                else "I do not know what knowledge to retrieve yet."
            )
            return ResponseResult(
                request_text=language_result.source_text,
                intent=language_result.intent,
                response_text=response_text,
                success=False,
                confidence=language_result.confidence,
                data={"entity": entity},
            )

        fact_text = " ".join(f"{self._format_fact(fact)}." for fact in facts)
        return ResponseResult(
            request_text=language_result.source_text,
            intent=language_result.intent,
            response_text=fact_text,
            confidence=language_result.confidence,
            data={
                "entity": entity,
                "facts": [fact.to_dict() for fact in facts],
            },
        )

    def _reason_response(self, language_result: LanguageResult) -> ResponseResult:
        entity = language_result.entities[0] if language_result.entities else ""
        results = (
            self.reasoning_manager.infer_entity(entity)
            if entity
            else self.reasoning_manager.infer()
        )

        if not results:
            response_text = (
                f"I could not infer anything new about {entity}."
                if entity
                else "I could not infer anything new yet."
            )
            return ResponseResult(
                request_text=language_result.source_text,
                intent=language_result.intent,
                response_text=response_text,
                success=False,
                confidence=language_result.confidence,
                data={"entity": entity, "inferences": []},
            )

        inference_text = " ".join(
            f"I inferred that {self._format_conclusion(result.conclusion)}."
            for result in results
        )
        return ResponseResult(
            request_text=language_result.source_text,
            intent=language_result.intent,
            response_text=inference_text,
            confidence=language_result.confidence,
            data={
                "entity": entity,
                "inferences": [result.to_dict() for result in results],
            },
        )

    def _unknown_response(self, language_result: LanguageResult) -> ResponseResult:
        return ResponseResult(
            request_text=language_result.source_text,
            intent=UNKNOWN,
            response_text="I do not understand that yet.",
            success=False,
            confidence=language_result.confidence,
        )

    def _find_latest_name_memory(self) -> tuple[MemoryRecord, MemoryType, str] | None:
        memories: list[tuple[MemoryRecord, MemoryType]] = [
            *(
                (record, MemoryType.LTM)
                for record in self.memory_manager.list_memories(MemoryType.LTM)
            ),
            *(
                (record, MemoryType.STM)
                for record in self.memory_manager.list_memories(MemoryType.STM)
            ),
        ]

        for record, memory_type in reversed(memories):
            match = NAME_MEMORY_PATTERN.search(record.content.strip())
            if match is not None:
                name = match.group(1).strip(" .?!,;:")
                if name:
                    return record, memory_type, name

        return None

    def _ensure_entity(self, name: str) -> None:
        if self.knowledge_manager.get_entity(name) is None:
            self.knowledge_manager.create_entity(name)

    def _ensure_is_a_relationship(self) -> None:
        if not any(
            relationship.name == IS_A_RELATION
            for relationship in self.knowledge_manager.list_relationships()
        ):
            self.knowledge_manager.create_relationship(
                IS_A_RELATION,
                description="Direct category relationship",
            )

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_response_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _format_fact(fact: Fact) -> str:
        if fact.relation == IS_A_RELATION:
            return f"{fact.entity} is {article_for(fact.target)} {fact.target}"

        return f"{fact.entity} {fact.relation} {fact.target}"

    @staticmethod
    def _format_conclusion(conclusion: str) -> str:
        parts = conclusion.split()
        if len(parts) == 3 and parts[1] == IS_A_RELATION:
            return f"{parts[0]} is {article_for(parts[2])} {parts[2]}"

        return conclusion


def article_for(value: str) -> str:
    """Return a simple English article for a response entity."""

    return "an" if value[:1].lower() in {"a", "e", "i", "o", "u"} else "a"


def run_response_demo(
    response_manager: ResponseManager | None = None,
    output: OutputFunction = print,
) -> list[ResponseResult]:
    """Run the Phase 7 end-to-end text interaction demo."""

    manager = response_manager or ResponseManager()
    demo_inputs = (
        "My name is Gurupavan",
        "What is my name?",
        "Dog is an Animal",
        "Animal is a LivingThing",
        "Reason about Dog",
    )
    results = [manager.respond(source_text) for source_text in demo_inputs]

    for result in results:
        output(result.response_text)

    return results
