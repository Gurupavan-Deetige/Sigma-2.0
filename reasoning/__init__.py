"""Sigma Reasoning System package exports."""

from reasoning.cycle_detector import CycleDetector, ReasoningCycleError
from reasoning.inference_engine import InferenceEngine
from reasoning.inference_rule import (
    IS_A_RELATION,
    IS_A_TRANSITIVE_RULE,
    InferenceRule,
    calculate_transitive_confidence,
    fact_statement,
)
from reasoning.reasoning_events import (
    REASONING_COMPLETED,
    REASONING_CYCLE_DETECTED,
    REASONING_EVENTS,
    REASONING_INFERENCE_CREATED,
    REASONING_LIMIT_REACHED,
    REASONING_STARTED,
    create_reasoning_event,
)
from reasoning.reasoning_limits import (
    MAX_DEPTH,
    MAX_INFERENCES,
    MAX_REASONING_TIME_SECONDS,
    ReasoningLimitError,
    ReasoningLimits,
)
from reasoning.reasoning_manager import ReasoningManager, run_reasoning_demo
from reasoning.reasoning_result import REASONING_TRANSITIVE, ReasoningResult

__all__ = [
    "IS_A_RELATION",
    "IS_A_TRANSITIVE_RULE",
    "MAX_DEPTH",
    "MAX_INFERENCES",
    "MAX_REASONING_TIME_SECONDS",
    "REASONING_COMPLETED",
    "REASONING_CYCLE_DETECTED",
    "REASONING_EVENTS",
    "REASONING_INFERENCE_CREATED",
    "REASONING_LIMIT_REACHED",
    "REASONING_STARTED",
    "REASONING_TRANSITIVE",
    "CycleDetector",
    "InferenceEngine",
    "InferenceRule",
    "ReasoningCycleError",
    "ReasoningLimitError",
    "ReasoningLimits",
    "ReasoningManager",
    "ReasoningResult",
    "calculate_transitive_confidence",
    "create_reasoning_event",
    "fact_statement",
    "run_reasoning_demo",
]
