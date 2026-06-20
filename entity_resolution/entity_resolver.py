"""Reference resolver for Sigma Entity Resolution Phase 8.5."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from conversation import ConversationManager
from entity_resolution.entity_buffer import EntityBuffer
from knowledge import KnowledgeManager
from memory import MemoryManager, MemoryType

PRONOUN_REFERENCES: set[str] = {"it", "that", "this"}
PROJECT_MEMORY_PATTERN = re.compile(
    r"\b(?:my\s+project\s+is|open\s+my)\s+(.+?project|.+?)\s*[.?!]*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class EntityResolutionResult:
    """Result of resolving a natural-language reference."""

    reference: str
    resolved_entity: str | None
    source: str
    confidence: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def resolved(self) -> bool:
        """Return whether the reference was resolved."""

        return self.resolved_entity is not None

    def __post_init__(self) -> None:
        if not isinstance(self.reference, str) or not self.reference.strip():
            raise ValueError("Entity resolution reference must not be empty.")

        if self.resolved_entity is not None and not self.resolved_entity.strip():
            raise ValueError("Resolved entity must not be empty when present.")

        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Entity resolution source must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Entity resolution confidence must be between 0.0 and 1.0.")

        if not isinstance(self.metadata, dict):
            raise ValueError("Entity resolution metadata must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the resolution result."""

        return {
            "reference": self.reference,
            "resolved_entity": self.resolved_entity,
            "resolved": self.resolved,
            "source": self.source,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


class EntityResolver:
    """Resolve references using conversation, entity buffer, memory, and knowledge."""

    def __init__(
        self,
        buffer: EntityBuffer | None = None,
        conversation_manager: ConversationManager | None = None,
        memory_manager: MemoryManager | None = None,
        knowledge_manager: KnowledgeManager | None = None,
    ) -> None:
        self.buffer = buffer or EntityBuffer()
        self.conversation_manager = conversation_manager
        self.memory_manager = memory_manager
        self.knowledge_manager = knowledge_manager

    def remember_entity(
        self,
        name: str,
        entity_type: str = "unknown",
        source: str = "manual",
        confidence: float = 1.0,
    ) -> None:
        """Add an entity mention to the local resolution buffer."""

        self.buffer.add_entity(
            name=name,
            entity_type=entity_type,
            source=source,
            confidence=confidence,
        )

    def resolve(
        self,
        reference: str,
        session_id: str | None = None,
    ) -> EntityResolutionResult:
        """Resolve a reference to the most likely entity."""

        normalized = reference.strip().lower()
        requested_type = self._requested_type(normalized)

        if not self._needs_resolution(normalized):
            return EntityResolutionResult(
                reference=reference,
                resolved_entity=reference.strip(),
                source="direct",
                confidence=1.0,
            )

        result = self._resolve_from_conversation(reference, session_id, requested_type)
        if result.resolved:
            return result

        result = self._resolve_from_buffer(reference, requested_type)
        if result.resolved:
            return result

        result = self._resolve_from_memory(reference, requested_type)
        if result.resolved:
            return result

        result = self._resolve_from_knowledge(reference, requested_type)
        if result.resolved:
            return result

        return EntityResolutionResult(
            reference=reference,
            resolved_entity=None,
            source="not_found",
            confidence=0.0,
        )

    def _resolve_from_conversation(
        self,
        reference: str,
        session_id: str | None,
        requested_type: str | None,
    ) -> EntityResolutionResult:
        if self.conversation_manager is None or session_id is None:
            return _not_found(reference)

        session = self.conversation_manager.get_session(session_id)
        if session is None:
            return _not_found(reference)

        if requested_type and requested_type in session.context:
            return EntityResolutionResult(
                reference=reference,
                resolved_entity=str(session.context[requested_type]),
                source="conversation",
                confidence=0.95,
                metadata={"entity_type": requested_type},
            )

        last_entity = str(session.context.get("last_entity", "")).strip()
        if last_entity:
            return EntityResolutionResult(
                reference=reference,
                resolved_entity=last_entity,
                source="conversation",
                confidence=0.9,
                metadata={"entity_type": session.context.get("last_entity_type", "unknown")},
            )

        return _not_found(reference)

    def _resolve_from_buffer(
        self,
        reference: str,
        requested_type: str | None,
    ) -> EntityResolutionResult:
        entity = self.buffer.latest(entity_type=requested_type)
        if entity is None:
            entity = self.buffer.latest()

        if entity is None:
            return _not_found(reference)

        return EntityResolutionResult(
            reference=reference,
            resolved_entity=entity.name,
            source="entity_buffer",
            confidence=entity.confidence,
            metadata={"entity_type": entity.entity_type},
        )

    def _resolve_from_memory(
        self,
        reference: str,
        requested_type: str | None,
    ) -> EntityResolutionResult:
        if self.memory_manager is None:
            return _not_found(reference)

        for memory_type in (MemoryType.LTM, MemoryType.STM):
            for record in reversed(self.memory_manager.list_memories(memory_type)):
                match = PROJECT_MEMORY_PATTERN.search(record.content.strip())
                if match is None:
                    continue

                entity = match.group(1).strip(" .?!,;:")
                entity_type = "project" if "project" in entity.lower() else "unknown"
                if requested_type is None or requested_type == entity_type:
                    return EntityResolutionResult(
                        reference=reference,
                        resolved_entity=entity,
                        source="memory",
                        confidence=0.75,
                        metadata={
                            "memory_id": record.id,
                            "memory_type": memory_type.value,
                            "entity_type": entity_type,
                        },
                    )

        return _not_found(reference)

    def _resolve_from_knowledge(
        self,
        reference: str,
        requested_type: str | None,
    ) -> EntityResolutionResult:
        if self.knowledge_manager is None:
            return _not_found(reference)

        facts = self.knowledge_manager.get_facts()
        for fact in reversed(facts):
            entity = fact.entity
            entity_type = "project" if "project" in entity.lower() else "unknown"
            if requested_type is None or requested_type == entity_type:
                return EntityResolutionResult(
                    reference=reference,
                    resolved_entity=entity,
                    source="knowledge",
                    confidence=0.6,
                    metadata={"fact_id": fact.id, "entity_type": entity_type},
                )

        return _not_found(reference)

    @staticmethod
    def _needs_resolution(normalized_reference: str) -> bool:
        return (
            normalized_reference in PRONOUN_REFERENCES
            or normalized_reference.startswith("that ")
            or normalized_reference.startswith("this ")
        )

    @staticmethod
    def _requested_type(normalized_reference: str) -> str | None:
        if "project" in normalized_reference:
            return "project"
        if "file" in normalized_reference:
            return "file"
        if "folder" in normalized_reference:
            return "folder"
        return None


def _not_found(reference: str) -> EntityResolutionResult:
    return EntityResolutionResult(
        reference=reference,
        resolved_entity=None,
        source="not_found",
        confidence=0.0,
    )
