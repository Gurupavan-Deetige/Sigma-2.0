"""Simple importance scoring for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from memory.memory_validator import MAX_IMPORTANCE, MIN_IMPORTANCE

KEYWORD_WEIGHTS: dict[str, int] = {
    "name": 3,
    "goal": 3,
    "project": 2,
    "important": 4,
}


def score_memory(content: str) -> int:
    """Assign an initial importance score using simple keyword rules."""

    if not content or not content.strip():
        return MIN_IMPORTANCE

    normalized_content = content.lower()
    score = MIN_IMPORTANCE

    for keyword, weight in KEYWORD_WEIGHTS.items():
        if keyword in normalized_content:
            score += weight

    if len(normalized_content) >= 120:
        score += 1

    return min(score, MAX_IMPORTANCE)
