"""Context builder for Sigma Local LLM Integration Phase 13."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from models.retrieval_service import RetrievalResult


@dataclass(frozen=True)
class LLMPromptPackage:
    """Prompt package sent to a local LLM helper."""

    model_name: str
    system_prompt: str
    user_prompt: str
    context: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("model_name", "system_prompt", "user_prompt"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"LLM prompt {field_name} must not be empty.")

        if not isinstance(self.context, dict):
            raise ValueError("LLM prompt context must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the prompt package."""

        return {
            "model_name": self.model_name,
            "system_prompt": self.system_prompt,
            "user_prompt": self.user_prompt,
            "context": self.context,
        }


class ContextBuilder:
    """Build bounded prompt packages from retrieval results."""

    def __init__(self, max_context_chars: int = 4000) -> None:
        if max_context_chars <= 0:
            raise ValueError("Maximum context characters must be positive.")

        self.max_context_chars = max_context_chars

    def build(
        self,
        query: str,
        retrieval_result: RetrievalResult,
        model_name: str,
    ) -> LLMPromptPackage:
        """Build a safe, bounded prompt package for a local LLM."""

        context = retrieval_result.to_dict()
        bounded_context = self._bounded_context(context)
        return LLMPromptPackage(
            model_name=model_name,
            system_prompt=(
                "You are a local helper for Sigma. Use only the provided Sigma "
                "context and do not claim direct database access."
            ),
            user_prompt=query,
            context=bounded_context,
        )

    def _bounded_context(self, context: dict[str, Any]) -> dict[str, Any]:
        serialized = str(context)
        if len(serialized) <= self.max_context_chars:
            return context

        return {
            "query": context.get("query", ""),
            "truncated": True,
            "context_preview": serialized[: self.max_context_chars],
        }
