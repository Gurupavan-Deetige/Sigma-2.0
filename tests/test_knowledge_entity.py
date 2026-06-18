"""Tests for Sigma Knowledge entities."""

from __future__ import annotations

import pytest

from knowledge import Entity


def test_entity_create_builds_node() -> None:
    entity = Entity.create("Dog", entity_type="animal", entity_id="entity-dog")

    assert entity.id == "entity-dog"
    assert entity.name == "Dog"
    assert entity.type == "animal"
    assert entity.created_at
    assert entity.to_dict() == {
        "id": "entity-dog",
        "name": "Dog",
        "type": "animal",
        "created_at": entity.created_at,
    }


def test_entity_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="Entity name"):
        Entity.create("")
