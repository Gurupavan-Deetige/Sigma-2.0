"""Rule-based intent detection for Sigma Language Understanding Phase 6."""

from __future__ import annotations

from enum import Enum

STORE_MEMORY = "STORE_MEMORY"
RETRIEVE_MEMORY = "RETRIEVE_MEMORY"
STORE_KNOWLEDGE = "STORE_KNOWLEDGE"
RETRIEVE_KNOWLEDGE = "RETRIEVE_KNOWLEDGE"
REASON = "REASON"
UNKNOWN = "UNKNOWN"


class LanguageIntent(str, Enum):
    """Supported language intents."""

    STORE_MEMORY = STORE_MEMORY
    RETRIEVE_MEMORY = RETRIEVE_MEMORY
    STORE_KNOWLEDGE = STORE_KNOWLEDGE
    RETRIEVE_KNOWLEDGE = RETRIEVE_KNOWLEDGE
    REASON = REASON
    UNKNOWN = UNKNOWN


def detect_intent(tokens: list[str]) -> LanguageIntent:
    """Detect the best supported intent using simple rules."""

    if not tokens:
        return LanguageIntent.UNKNOWN

    token_set = set(tokens)

    if _is_name_statement(tokens):
        return LanguageIntent.STORE_MEMORY

    if _is_memory_retrieval(tokens):
        return LanguageIntent.RETRIEVE_MEMORY

    if _is_reason_request(tokens):
        return LanguageIntent.REASON

    if _is_knowledge_statement(tokens):
        return LanguageIntent.STORE_KNOWLEDGE

    if _is_knowledge_retrieval(tokens, token_set):
        return LanguageIntent.RETRIEVE_KNOWLEDGE

    if {"remember", "store", "save"} & token_set:
        return LanguageIntent.STORE_MEMORY

    return LanguageIntent.UNKNOWN


def confidence_for_intent(intent: LanguageIntent, entities: list[str]) -> float:
    """Return an initial confidence score for a rule-based intent."""

    if intent == LanguageIntent.UNKNOWN:
        return 0.0

    if intent in {LanguageIntent.STORE_MEMORY, LanguageIntent.STORE_KNOWLEDGE}:
        return 1.0 if entities else 0.7

    return 1.0


def _is_name_statement(tokens: list[str]) -> bool:
    return len(tokens) >= 4 and tokens[:3] == ["my", "name", "is"]


def _is_memory_retrieval(tokens: list[str]) -> bool:
    joined = " ".join(tokens)
    return (
        joined in {"what is my name", "whats my name", "who am i"}
        or ("retrieve" in tokens and "memory" in tokens)
        or ("recall" in tokens and "memory" in tokens)
        or (tokens[:3] == ["what", "is", "my"] and "name" in tokens)
    )


def _is_reason_request(tokens: list[str]) -> bool:
    return any(token in tokens for token in ("reason", "infer", "deduce", "conclude"))


def _is_knowledge_statement(tokens: list[str]) -> bool:
    return len(tokens) >= 3 and "is" in tokens and tokens[0] != "what"


def _is_knowledge_retrieval(tokens: list[str], token_set: set[str]) -> bool:
    return (
        tokens[0] in {"what", "who"}
        and "is" in token_set
        and not _is_memory_retrieval(tokens)
    ) or ("retrieve" in token_set and "knowledge" in token_set)
