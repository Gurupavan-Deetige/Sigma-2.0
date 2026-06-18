"""Tests for Sigma Knowledge relationships."""

from __future__ import annotations

import pytest

from knowledge import Relationship


def test_relationship_create_builds_connection_type() -> None:
    relationship = Relationship.create(
        "IS_A",
        description="Direct category relationship",
        relationship_id="relationship-is-a",
    )

    assert relationship.id == "relationship-is-a"
    assert relationship.name == "IS_A"
    assert relationship.description == "Direct category relationship"
    assert relationship.to_dict() == {
        "id": "relationship-is-a",
        "name": "IS_A",
        "description": "Direct category relationship",
    }


def test_relationship_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="Relationship name"):
        Relationship.create("")
