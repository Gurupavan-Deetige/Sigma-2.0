"""Truth tracking for Sigma Knowledge System Phase 4."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from knowledge.fact import Fact

VALIDATION_ACCEPTED = "accepted"
VALIDATION_CONFLICT = "conflict"


class TruthTracker:
    """Track direct fact confidence without deleting conflicting facts."""

    def assign_statuses(self, facts: Iterable[Fact]) -> dict[str, str]:
        """Assign validation statuses for direct facts.

        Facts with the same entity and relation but different targets can
        coexist. When targets conflict, the highest-confidence fact is marked
        accepted and lower-confidence facts are marked conflict.
        """

        grouped_facts: dict[tuple[str, str], list[Fact]] = defaultdict(list)
        for fact in facts:
            grouped_facts[self._group_key(fact)].append(fact)

        statuses: dict[str, str] = {}
        for group in grouped_facts.values():
            targets = {fact.target.casefold() for fact in group}
            if len(targets) <= 1:
                statuses.update({fact.id: VALIDATION_ACCEPTED for fact in group})
                continue

            highest_confidence = max(fact.confidence for fact in group)
            for fact in group:
                statuses[fact.id] = (
                    VALIDATION_ACCEPTED
                    if fact.confidence >= highest_confidence
                    else VALIDATION_CONFLICT
                )

        return statuses

    def validation_status_for(self, fact: Fact, related_facts: Iterable[Fact]) -> str:
        """Return the validation status for a fact within a related fact set."""

        statuses = self.assign_statuses([*related_facts, fact])
        return statuses[fact.id]

    @staticmethod
    def _group_key(fact: Fact) -> tuple[str, str]:
        return (fact.entity.casefold(), fact.relation.casefold())
