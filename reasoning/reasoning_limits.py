"""Safety limits for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from dataclasses import dataclass

MAX_DEPTH = 10
MAX_INFERENCES = 100
MAX_REASONING_TIME_SECONDS = 5.0


class ReasoningLimitError(RuntimeError):
    """Raised when a reasoning safety limit is reached."""


@dataclass(frozen=True)
class ReasoningLimits:
    """Configurable reasoning safety limits."""

    max_depth: int = MAX_DEPTH
    max_inferences: int = MAX_INFERENCES
    max_reasoning_time_seconds: float = MAX_REASONING_TIME_SECONDS

    def __post_init__(self) -> None:
        if self.max_depth <= 0:
            raise ValueError("max_depth must be greater than zero.")

        if self.max_inferences <= 0:
            raise ValueError("max_inferences must be greater than zero.")

        if self.max_reasoning_time_seconds <= 0:
            raise ValueError("max_reasoning_time_seconds must be greater than zero.")
