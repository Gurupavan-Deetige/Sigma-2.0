"""Tests for Sigma SQLite Knowledge Graph."""

from __future__ import annotations

import sqlite3

import pytest

from knowledge import Entity, Fact, KnowledgeGraph, Relationship


def test_knowledge_graph_creates_sqlite_storage(tmp_path) -> None:
    db_path = tmp_path / "sigma_knowledge.db"

    KnowledgeGraph(db_path)

    assert db_path.exists()
    with sqlite3.connect(db_path) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }

    assert {"entities", "relationships", "facts"}.issubset(tables)


def test_knowledge_graph_stores_and_retrieves_entity(tmp_path) -> None:
    graph = KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    entity = Entity.create("Dog", entity_type="animal", entity_id="entity-dog")

    graph.add_entity(entity)
    retrieved = graph.retrieve_entity("Dog")

    assert retrieved == entity
    assert graph.retrieve_entity("entity-dog") == entity


def test_knowledge_graph_stores_and_lists_relationships(tmp_path) -> None:
    graph = KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    relationship = Relationship.create("IS_A", "Category relationship")

    graph.add_relationship(relationship)

    assert graph.retrieve_relationship("IS_A") == relationship
    assert graph.list_relationships() == [relationship]


def test_knowledge_graph_stores_retrieves_updates_and_deletes_fact(tmp_path) -> None:
    graph = KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    fact = Fact.create(
        "Dog",
        "IS_A",
        "Animal",
        confidence=0.95,
        fact_id="fact-dog-animal",
    )

    graph.add_fact(fact)
    retrieved = graph.retrieve_fact("fact-dog-animal")
    assert retrieved == fact

    fact.target = "Mammal"
    graph.update_fact(fact)
    assert graph.retrieve_fact("fact-dog-animal").target == "Mammal"  # type: ignore[union-attr]

    graph.delete_fact("fact-dog-animal")
    assert graph.retrieve_fact("fact-dog-animal") is None


def test_knowledge_graph_filters_facts_directly(tmp_path) -> None:
    graph = KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    graph.add_fact(Fact.create("Dog", "IS_A", "Animal", fact_id="dog-animal"))
    graph.add_fact(Fact.create("Animal", "IS_A", "LivingThing", fact_id="animal-life"))

    facts = graph.retrieve_facts(entity="Dog", relation="IS_A")

    assert [fact.id for fact in facts] == ["dog-animal"]


def test_knowledge_graph_rejects_updating_missing_fact(tmp_path) -> None:
    graph = KnowledgeGraph(tmp_path / "sigma_knowledge.db")
    fact = Fact.create("Dog", "IS_A", "Animal", fact_id="missing")

    with pytest.raises(KeyError, match="not stored"):
        graph.update_fact(fact)
