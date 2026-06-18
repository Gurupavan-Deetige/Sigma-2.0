"""Inference rules for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from dataclasses import dataclass

from knowledge.fact import Fact
from reasoning.reasoning_result import REASONING_TRANSITIVE, ReasoningResult

IS_A_RELATION = "IS_A"


@dataclass(frozen=True)
class InferenceRule:
    """A simple named inference rule."""

    name: str
    relation: str
    reasoning_type: str

    def applies_to(self, first_fact: Fact, second_fact: Fact) -> bool:
        """Return whether this rule can combine two facts."""

        return (
            first_fact.relation == self.relation
            and second_fact.relation == self.relation
            and first_fact.target == second_fact.entity
        )

    def apply(self, first_fact: Fact, second_fact: Fact) -> ReasoningResult:
        """Apply this rule to two facts and return an inferred conclusion."""

        if not self.applies_to(first_fact, second_fact):
            raise ValueError("Facts do not satisfy this inference rule.")

        conclusion = f"{first_fact.entity} {self.relation} {second_fact.target}"
        confidence = calculate_transitive_confidence(first_fact, second_fact)

        return ReasoningResult(
            source_fact_1=fact_statement(first_fact),
            source_fact_2=fact_statement(second_fact),
            conclusion=conclusion,
            confidence=confidence,
            reasoning_type=self.reasoning_type,
            inference_chain=(fact_statement(first_fact), fact_statement(second_fact)),
        )


IS_A_TRANSITIVE_RULE = InferenceRule(
    name="IS_A_TRANSITIVE",
    relation=IS_A_RELATION,
    reasoning_type=REASONING_TRANSITIVE,
)


def fact_statement(fact: Fact) -> str:
    """Return the readable statement for a fact."""

    return f"{fact.entity} {fact.relation} {fact.target}"


def calculate_transitive_confidence(first_fact: Fact, second_fact: Fact) -> float:
    """Return a simple confidence score for a transitive conclusion."""

    return round(min(first_fact.confidence, second_fact.confidence) * 0.95, 2)
