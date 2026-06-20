"""LLM manager for Sigma Local LLM Integration Phase 13."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from kernel.kernel import SigmaKernel
from models.context_builder import ContextBuilder, LLMPromptPackage
from models.llm_provider import LocalLLMProvider
from models.model_manager import ModelManager
from models.retrieval_service import RetrievalResult, RetrievalService
from protocol import DEFAULT_TARGET, ProtocolEvent, create_event

LLM_REQUESTED = "LLM_REQUESTED"
LLM_CONTEXT_BUILT = "LLM_CONTEXT_BUILT"
LLM_RESPONSE_RECEIVED = "LLM_RESPONSE_RECEIVED"
LLM_FAILED = "LLM_FAILED"

LLM_EVENTS: tuple[str, ...] = (
    LLM_REQUESTED,
    LLM_CONTEXT_BUILT,
    LLM_RESPONSE_RECEIVED,
    LLM_FAILED,
)


def create_llm_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "LLMManager",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for local LLM operations."""

    if event_name not in LLM_EVENTS:
        raise ValueError(f"Unknown LLM event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )


@dataclass(frozen=True)
class LLMResponse:
    """Response returned by a local LLM helper request."""

    query: str
    model_name: str
    response_text: str
    prompt_package: LLMPromptPackage
    success: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the response."""

        return {
            "query": self.query,
            "model_name": self.model_name,
            "response_text": self.response_text,
            "prompt_package": self.prompt_package.to_dict(),
            "success": self.success,
        }


class LLMManager:
    """Coordinate retrieval, context building, and local LLM generation."""

    def __init__(
        self,
        retrieval_service: RetrievalService | None = None,
        context_builder: ContextBuilder | None = None,
        provider: LocalLLMProvider | None = None,
        model_manager: ModelManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.retrieval_service = retrieval_service or RetrievalService()
        self.context_builder = context_builder or ContextBuilder()
        self.provider = provider or LocalLLMProvider()
        self.model_manager = model_manager or ModelManager()
        self.kernel = kernel or SigmaKernel()

    def request(
        self,
        query: str,
        session_id: str | None = None,
        model_name: str = "TinyLlama",
    ) -> LLMResponse:
        """Request local LLM assistance using Sigma-managed context."""

        self._publish(
            LLM_REQUESTED,
            {
                "query": query,
                "session_id": session_id or "",
                "model_name": model_name,
            },
        )

        try:
            retrieval_result = self.retrieval_service.collect(query, session_id=session_id)
            prompt_package = self.context_builder.build(
                query=query,
                retrieval_result=retrieval_result,
                model_name=model_name,
            )
            self._publish(LLM_CONTEXT_BUILT, self._context_payload(retrieval_result))
            response_text = self.provider.generate(prompt_package)
        except Exception as exc:
            fallback_package = LLMPromptPackage(
                model_name=model_name,
                system_prompt="Local helper request failed before context could be used.",
                user_prompt=query,
                context={},
            )
            response = LLMResponse(
                query=query,
                model_name=model_name,
                response_text=str(exc),
                prompt_package=fallback_package,
                success=False,
            )
            self._publish(LLM_FAILED, response.to_dict())
            return response

        response = LLMResponse(
            query=query,
            model_name=model_name,
            response_text=response_text,
            prompt_package=prompt_package,
        )
        self._publish(LLM_RESPONSE_RECEIVED, response.to_dict())
        return response

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_llm_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _context_payload(retrieval_result: RetrievalResult) -> dict[str, int | str]:
        return {
            "query": retrieval_result.query,
            "memory_count": len(retrieval_result.memories),
            "knowledge_count": len(retrieval_result.knowledge),
            "conversation_count": len(retrieval_result.conversation),
        }
