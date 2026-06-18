"""Rule-based tokenization for Sigma Language Understanding Phase 6."""

from __future__ import annotations

import re

TOKEN_PATTERN = re.compile(r"[a-z0-9']+")


def normalize_text(text: str) -> str:
    """Normalize user text for rule-based language processing."""

    if not isinstance(text, str):
        raise ValueError("Text must be a string.")

    return " ".join(text.strip().lower().split())


def tokenize(text: str) -> list[str]:
    """Split normalized text into lowercase tokens."""

    normalized_text = normalize_text(text)
    return TOKEN_PATTERN.findall(normalized_text)
