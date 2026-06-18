"""Rule-based entity extraction for Sigma Language Understanding Phase 6."""

from __future__ import annotations

import re

from language.intent import LanguageIntent

TRAILING_PUNCTUATION = " .?!,;:"


def extract_entities(source_text: str, intent: LanguageIntent) -> list[str]:
    """Extract important values from source text for a supported intent."""

    if not isinstance(source_text, str):
        raise ValueError("Source text must be a string.")

    if intent == LanguageIntent.STORE_MEMORY:
        return _extract_name_statement_entity(source_text)

    if intent == LanguageIntent.STORE_KNOWLEDGE:
        return _extract_is_a_entities(source_text)

    if intent in {LanguageIntent.RETRIEVE_KNOWLEDGE, LanguageIntent.REASON}:
        return _extract_query_entity(source_text)

    return []


def _extract_name_statement_entity(source_text: str) -> list[str]:
    match = re.search(r"\bmy\s+name\s+is\s+(.+)$", source_text.strip(), re.IGNORECASE)
    if not match:
        return []

    entity = _clean_entity(match.group(1))
    return [entity] if entity else []


def _extract_is_a_entities(source_text: str) -> list[str]:
    match = re.match(
        r"^\s*(.+?)\s+is\s+(?:(?:an|a|the)\s+)?(.+?)\s*[.?!]*\s*$",
        source_text,
        re.IGNORECASE,
    )
    if not match:
        return []

    source_entity = _clean_entity(match.group(1))
    target_entity = _clean_entity(match.group(2))
    return [entity for entity in (source_entity, target_entity) if entity]


def _extract_query_entity(source_text: str) -> list[str]:
    match = re.search(r"\b(?:what|who)\s+is\s+(.+?)\s*[?!.]*$", source_text, re.IGNORECASE)
    if match:
        entity = _clean_entity(match.group(1))
        return [entity] if entity and entity.lower() not in {"my name"} else []

    match = re.search(r"\b(?:reason|infer|deduce|conclude)\s+(?:about\s+)?(.+)$", source_text, re.IGNORECASE)
    if match:
        entity = _clean_entity(match.group(1))
        return [entity] if entity else []

    return []


def _clean_entity(value: str) -> str:
    return value.strip(TRAILING_PUNCTUATION).strip()
