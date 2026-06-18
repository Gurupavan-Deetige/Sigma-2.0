"""Central interface for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from kernel.kernel import SigmaKernel
from knowledge.entity import Entity, current_timestamp
from knowledge.fact import Fact
from knowledge.knowledge_events import (
    KNOWLEDGE_ENTITY_CREATED,
    KNOWLEDGE_FACT_DELETED,
    KNOWLEDGE_FACT_STORED,
    KNOWLEDGE_FACT_UPDATED,
    KNOWLEDGE_RELATIONSHIP_CREATED,
    create_knowledge_event,
)
from knowledge.knowledge_graph import KnowledgeGraph
from knowledge.relationship import Relationship
from knowledge.truth_tracker import TruthTracker
from protocol import ProtocolEvent

OutputFunction = Callable[[str], None]


class KnowledgeManager:
    """Central interface for entities, relationships, facts, and events."""

    def __init__(
        self,
        graph: KnowledgeGraph | None = None,
        truth_tracker: TruthTracker | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.graph = graph or KnowledgeGraph()
        self.truth_tracker = truth_tracker or TruthTracker()
        self.kernel = kernel or SigmaKernel()

    def create_entity(
        self,
        name: str,
        entity_type: str = "concept",
        entity_id: str | None = None,
    ) -> Entity:
        """Create and store a knowledge entity."""

        entity = self.graph.add_entity(
            Entity.create(name=name, entity_type=entity_type, entity_id=entity_id)
        )
        self._publish(
            KNOWLEDGE_ENTITY_CREATED,
            {
                "entity_id": entity.id,
                "name": entity.name,
                "type": entity.type,
            },
        )
        return entity

    def create_relationship(
        self,
        name: str,
        description: str = "",
        relationship_id: str | None = None,
    ) -> Relationship:
        """Create and store a relationship type."""

        relationship = self.graph.add_relationship(
            Relationship.create(
                name=name,
                description=description,
                relationship_id=relationship_id,
            )
        )
        self._publish(
            KNOWLEDGE_RELATIONSHIP_CREATED,
            {
                "relationship_id": relationship.id,
                "name": relationship.name,
            },
        )
        return relationship

    def store_fact(
        self,
        entity: str,
        relation: str,
        target: str,
        confidence: float = 1.0,
        source: str = "user",
        fact_id: str | None = None,
    ) -> Fact:
        """Store a direct fact and refresh truth tracking for its group."""

        fact = self.graph.add_fact(
            Fact.create(
                entity=entity,
                relation=relation,
                target=target,
                confidence=confidence,
                source=source,
                fact_id=fact_id,
            )
        )
        self._refresh_truth_statuses(entity, relation)
        stored_fact = self.graph.retrieve_fact(fact.id)
        if stored_fact is None:
            raise RuntimeError(f"Fact '{fact.id}' was not stored.")

        self._publish(KNOWLEDGE_FACT_STORED, self._fact_payload(stored_fact))
        return stored_fact

    def get_entity(self, identifier: str) -> Entity | None:
        """Retrieve an entity by ID or name."""

        return self.graph.retrieve_entity(identifier)

    def get_facts(
        self,
        entity: str | None = None,
        relation: str | None = None,
        target: str | None = None,
    ) -> list[Fact]:
        """Retrieve direct facts only. No inference or traversal is performed."""

        return self.graph.retrieve_facts(entity=entity, relation=relation, target=target)

    def list_relationships(self) -> list[Relationship]:
        """Return stored relationship types."""

        return self.graph.list_relationships()

    def update_fact(
        self,
        fact_id: str,
        entity: str | None = None,
        relation: str | None = None,
        target: str | None = None,
        confidence: float | None = None,
        source: str | None = None,
    ) -> Fact:
        """Update a fact and refresh truth tracking."""

        fact = self.graph.retrieve_fact(fact_id)
        if fact is None:
            raise KeyError(f"Fact '{fact_id}' is not stored.")

        old_group = (fact.entity, fact.relation)

        if entity is not None:
            fact.entity = entity

        if relation is not None:
            fact.relation = relation

        if target is not None:
            fact.target = target

        if confidence is not None:
            fact.confidence = confidence

        if source is not None:
            fact.source = source

        fact.timestamp = current_timestamp()
        fact = Fact(**fact.to_dict())  # Re-run dataclass validation after mutation.
        self.graph.update_fact(fact)

        self._refresh_truth_statuses(*old_group)
        self._refresh_truth_statuses(fact.entity, fact.relation)

        updated_fact = self.graph.retrieve_fact(fact.id)
        if updated_fact is None:
            raise RuntimeError(f"Fact '{fact.id}' was not updated.")

        self._publish(KNOWLEDGE_FACT_UPDATED, self._fact_payload(updated_fact))
        return updated_fact

    def delete_fact(self, fact_id: str) -> None:
        """Delete a fact and refresh truth tracking for its old group."""

        fact = self.graph.retrieve_fact(fact_id)
        if fact is None:
            raise KeyError(f"Fact '{fact_id}' is not stored.")

        self.graph.delete_fact(fact_id)
        self._refresh_truth_statuses(fact.entity, fact.relation)
        self._publish(KNOWLEDGE_FACT_DELETED, self._fact_payload(fact))

    def _refresh_truth_statuses(self, entity: str, relation: str) -> None:
        facts = self.graph.retrieve_facts(entity=entity, relation=relation)
        statuses = self.truth_tracker.assign_statuses(facts)
        for fact_id, status in statuses.items():
            self.graph.update_fact_validation_status(fact_id, status)

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_knowledge_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _fact_payload(fact: Fact) -> dict[str, str | float]:
        return {
            "fact_id": fact.id,
            "entity": fact.entity,
            "relation": fact.relation,
            "target": fact.target,
            "confidence": fact.confidence,
            "validation_status": fact.validation_status,
        }


def run_knowledge_demo(
    knowledge_manager: KnowledgeManager | None = None,
    output: OutputFunction = print,
) -> list[Fact]:
    """Store and retrieve direct Phase 4 demo facts without inference."""

    manager = knowledge_manager or KnowledgeManager()
    manager.create_entity("Dog", entity_type="animal", entity_id="demo-dog")
    manager.create_entity("Animal", entity_type="category", entity_id="demo-animal")
    manager.create_entity(
        "LivingThing",
        entity_type="category",
        entity_id="demo-living-thing",
    )
    manager.create_relationship(
        "IS_A",
        description="Direct category relationship",
        relationship_id="demo-is-a",
    )

    dog_fact = manager.store_fact(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        source="demo",
        fact_id="demo-dog-is-a-animal",
    )
    animal_fact = manager.store_fact(
        "Animal",
        "IS_A",
        "LivingThing",
        confidence=0.95,
        source="demo",
        fact_id="demo-animal-is-a-livingthing",
    )

    retrieved_facts = [
        *manager.get_facts(entity="Dog", relation="IS_A", target="Animal"),
        *manager.get_facts(entity="Animal", relation="IS_A", target="LivingThing"),
    ]

    output(f"Stored: {dog_fact.entity} {dog_fact.relation} {dog_fact.target}")
    output(f"Stored: {animal_fact.entity} {animal_fact.relation} {animal_fact.target}")
    for fact in retrieved_facts:
        output(f"Retrieved: {fact.entity} {fact.relation} {fact.target}")

    return retrieved_facts
