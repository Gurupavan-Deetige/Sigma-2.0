"""Retrieval service for Sigma Local LLM Integration Phase 13."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from conversation import ConversationManager
from knowledge import Fact, KnowledgeManager
from memory import MemoryManager, MemoryRecord, MemoryType


@dataclass(frozen=True)
class RetrievalResult:
    """Context gathered for a local LLM without direct database access."""

    query: str
    memories: list[dict[str, Any]] = field(default_factory=list)
    knowledge: list[dict[str, Any]] = field(default_factory=list)
    conversation: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the retrieval result."""

        return {
            "query": self.query,
            "memories": self.memories,
            "knowledge": self.knowledge,
            "conversation": self.conversation,
        }


class RetrievalService:
    """Collect relevant Sigma context through manager APIs only."""

    def __init__(
        self,
        memory_manager: MemoryManager | None = None,
        knowledge_manager: KnowledgeManager | None = None,
        conversation_manager: ConversationManager | None = None,
        max_items: int = 5,
    ) -> None:
        if max_items <= 0:
            raise ValueError("Retrieval max_items must be positive.")

        self.memory_manager = memory_manager
        self.knowledge_manager = knowledge_manager
        self.conversation_manager = conversation_manager
        self.max_items = max_items

    def collect(self, query: str, session_id: str | None = None) -> RetrievalResult:
        """Collect memories, knowledge, and conversation context for a query."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Retrieval query must not be empty.")

        return RetrievalResult(
            query=query,
            memories=[record.to_dict() for record in self._relevant_memories(query)],
            knowledge=[fact.to_dict() for fact in self._relevant_facts(query)],
            conversation=self._conversation_context(session_id),
        )

    def _relevant_memories(self, query: str) -> list[MemoryRecord]:
        if self.memory_manager is None:
            return []

        records = [
            *self.memory_manager.list_memories(MemoryType.LTM),
            *self.memory_manager.list_memories(MemoryType.STM),
        ]
        relevant = [record for record in records if _matches(query, record.content)]
        return (relevant or records)[-self.max_items :]

    def _relevant_facts(self, query: str) -> list[Fact]:
        if self.knowledge_manager is None:
            return []

        facts = self.knowledge_manager.get_facts()
        relevant = [
            fact
            for fact in facts
            if _matches(query, f"{fact.entity} {fact.relation} {fact.target}")
        ]
        return (relevant or facts)[-self.max_items :]

    def _conversation_context(self, session_id: str | None) -> list[dict[str, str]]:
        if self.conversation_manager is None or session_id is None:
            return []

        return self.conversation_manager.get_context_window(session_id)[-self.max_items :]


def _matches(query: str, value: str) -> bool:
    query_terms = {term for term in query.lower().split() if len(term) > 2}
    value_lower = value.lower()
    return any(term in value_lower for term in query_terms)
