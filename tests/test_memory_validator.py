"""Tests for Sigma Memory validation."""

from __future__ import annotations

import pytest

from memory import (
    MemoryRecord,
    MemoryValidationError,
    validate_confidence,
    validate_content,
    validate_importance,
    validate_memory_id,
    validate_memory_record,
)


def test_memory_validator_accepts_valid_record() -> None:
    record = MemoryRecord.create(
        "A valid memory",
        importance=5,
        confidence=0.75,
        source="test",
    )

    assert validate_memory_record(record) is True


def test_memory_validator_rejects_empty_content() -> None:
    with pytest.raises(MemoryValidationError, match="content"):
        validate_content("")


def test_memory_validator_rejects_invalid_id() -> None:
    with pytest.raises(MemoryValidationError, match="ID"):
        validate_memory_id(" ")


def test_memory_validator_rejects_invalid_importance() -> None:
    with pytest.raises(MemoryValidationError, match="importance"):
        validate_importance(11)


def test_memory_validator_rejects_invalid_confidence() -> None:
    with pytest.raises(MemoryValidationError, match="confidence"):
        validate_confidence(1.5)
