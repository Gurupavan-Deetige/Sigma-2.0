"""Validation for Sigma Memory Kit records."""

from __future__ import annotations

from memory.memory_record import MemoryRecord

MIN_IMPORTANCE = 0
MAX_IMPORTANCE = 10
MIN_CONFIDENCE = 0.0
MAX_CONFIDENCE = 1.0


class MemoryValidationError(ValueError):
    """Raised when memory data fails validation."""


def validate_memory_id(memory_id: str) -> bool:
    """Validate a memory ID."""

    if not isinstance(memory_id, str) or not memory_id.strip():
        raise MemoryValidationError("Memory ID must be a non-empty string.")

    return True


def validate_content(content: str) -> bool:
    """Validate memory content."""

    if not isinstance(content, str) or not content.strip():
        raise MemoryValidationError("Memory content must not be empty.")

    return True


def validate_importance(importance: int) -> bool:
    """Validate memory importance."""

    if not isinstance(importance, int):
        raise MemoryValidationError("Memory importance must be an integer.")

    if not MIN_IMPORTANCE <= importance <= MAX_IMPORTANCE:
        raise MemoryValidationError(
            f"Memory importance must be between {MIN_IMPORTANCE} and {MAX_IMPORTANCE}."
        )

    return True


def validate_confidence(confidence: float) -> bool:
    """Validate memory confidence."""

    if not isinstance(confidence, int | float):
        raise MemoryValidationError("Memory confidence must be a number.")

    if not MIN_CONFIDENCE <= float(confidence) <= MAX_CONFIDENCE:
        raise MemoryValidationError(
            f"Memory confidence must be between {MIN_CONFIDENCE} and {MAX_CONFIDENCE}."
        )

    return True


def validate_memory_record(record: MemoryRecord) -> bool:
    """Validate a complete memory record."""

    if not isinstance(record, MemoryRecord):
        raise MemoryValidationError("Expected a MemoryRecord instance.")

    validate_memory_id(record.id)
    validate_content(record.content)
    validate_importance(record.importance)
    validate_confidence(record.confidence)

    if not isinstance(record.source, str) or not record.source.strip():
        raise MemoryValidationError("Memory source must be a non-empty string.")

    if not isinstance(record.timestamp, str) or not record.timestamp.strip():
        raise MemoryValidationError("Memory timestamp must be a non-empty string.")

    if not isinstance(record.last_accessed, str) or not record.last_accessed.strip():
        raise MemoryValidationError("Memory last_accessed must be a non-empty string.")

    return True
