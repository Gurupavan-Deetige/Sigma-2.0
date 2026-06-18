"""Reasoning result model for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from dataclasses import dataclass

REASONING_TRANSITIVE = "TRANSITIVE"


@dataclass(frozen=True)
class ReasoningResult:
    """A single inferred conclusion produced from existing facts."""

    source_fact_1: str
    source_fact_2: str
    conclusion: str
    confidence: float
    reasoning_type: str = REASONING_TRANSITIVE
    inferred: bool = True
    inference_chain: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.source_fact_1.strip():
            raise ValueError("Reasoning result source_fact_1 must not be empty.")

        if not self.source_fact_2.strip():
            raise ValueError("Reasoning result source_fact_2 must not be empty.")

        if not self.conclusion.strip():
            raise ValueError("Reasoning result conclusion must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Reasoning result confidence must be between 0.0 and 1.0.")

        if not self.reasoning_type.strip():
            raise ValueError("Reasoning result reasoning_type must not be empty.")

    def to_dict(self) -> dict[str, str | float | bool | tuple[str, ...]]:
        """Return the required dictionary representation."""

        return {
            "source_fact_1": self.source_fact_1,
            "source_fact_2": self.source_fact_2,
            "conclusion": self.conclusion,
            "confidence": self.confidence,
            "reasoning_type": self.reasoning_type,
            "inferred": self.inferred,
            "inference_chain": self.inference_chain,
        }
