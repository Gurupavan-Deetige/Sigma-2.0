"""Cycle detection for Sigma Reasoning System Phase 5."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from knowledge.fact import Fact
from reasoning.inference_rule import IS_A_RELATION


class ReasoningCycleError(RuntimeError):
    """Raised when a reasoning cycle is detected."""


class CycleDetector:
    """Detect cycles in direct IS_A facts before transitive reasoning."""

    def ensure_no_cycles(self, facts: Iterable[Fact]) -> None:
        """Raise ReasoningCycleError if an IS_A cycle exists."""

        graph: dict[str, list[str]] = defaultdict(list)
        for fact in facts:
            if fact.relation == IS_A_RELATION:
                graph[fact.entity].append(fact.target)

        visited: set[str] = set()
        active: set[str] = set()
        path: list[str] = []

        for node in list(graph):
            if node not in visited:
                self._visit(node, graph, visited, active, path)

    def has_cycle(self, facts: Iterable[Fact]) -> bool:
        """Return whether an IS_A cycle exists."""

        try:
            self.ensure_no_cycles(facts)
        except ReasoningCycleError:
            return True

        return False

    def _visit(
        self,
        node: str,
        graph: dict[str, list[str]],
        visited: set[str],
        active: set[str],
        path: list[str],
    ) -> None:
        visited.add(node)
        active.add(node)
        path.append(node)

        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                self._visit(neighbor, graph, visited, active, path)
            elif neighbor in active:
                cycle_start = path.index(neighbor)
                cycle = [*path[cycle_start:], neighbor]
                raise ReasoningCycleError(
                    f"Reasoning cycle detected: {' -> '.join(cycle)}"
                )

        active.remove(node)
        path.pop()
