"""Local LLM provider abstraction for Sigma Local LLM Integration Phase 13."""

from __future__ import annotations

from models.context_builder import LLMPromptPackage

SUPPORTED_LOCAL_MODELS: tuple[str, ...] = (
    "TinyLlama",
    "Phi",
    "Gemma",
    "Qwen",
    "GGUF",
)


class LocalLLMProvider:
    """Offline local LLM provider interface with simulated generation."""

    def __init__(self, supported_models: tuple[str, ...] = SUPPORTED_LOCAL_MODELS) -> None:
        self.supported_models = supported_models

    def supports(self, model_name: str) -> bool:
        """Return whether the provider supports a local model family."""

        return any(model_name.lower().startswith(model.lower()) for model in self.supported_models)

    def generate(self, prompt_package: LLMPromptPackage) -> str:
        """Generate a local helper response from a prompt package."""

        if not self.supports(prompt_package.model_name):
            raise ValueError(f"Unsupported local model: {prompt_package.model_name}")

        context = prompt_package.context
        memory_count = len(context.get("memories", []))
        knowledge_count = len(context.get("knowledge", []))
        conversation_count = len(context.get("conversation", []))
        return (
            "Local helper response prepared with "
            f"{memory_count} memories, {knowledge_count} facts, "
            f"and {conversation_count} conversation messages."
        )
