"""Model metadata registry for Sigma Model Manager Phase 2."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ModelMetadata:
    """Metadata for a future model, with simulated load state."""

    model_name: str
    model_type: str
    version: str
    loaded: bool = False
    path: str | None = None

    def __post_init__(self) -> None:
        if not self.model_name.strip():
            raise ValueError("Model name must not be empty.")

        if not self.model_type.strip():
            raise ValueError("Model type must not be empty.")

        if not self.version.strip():
            raise ValueError("Model version must not be empty.")

    def to_dict(self) -> dict[str, str | bool | None]:
        """Return metadata in the Phase 2 external shape."""

        return {
            "name": self.model_name,
            "type": self.model_type,
            "version": self.version,
            "loaded": self.loaded,
            "path": self.path,
        }


class ModelManager:
    """Register, retrieve, and simulate loading future Sigma models."""

    def __init__(self) -> None:
        self._models: dict[str, ModelMetadata] = {}

    def register_model(
        self,
        model_name: str,
        model_type: str,
        version: str,
        path: str | None = None,
    ) -> ModelMetadata:
        """Register model metadata."""

        if model_name in self._models:
            raise ValueError(f"Model '{model_name}' is already registered.")

        metadata = ModelMetadata(
            model_name=model_name,
            model_type=model_type,
            version=version,
            path=path,
        )
        self._models[model_name] = metadata
        return metadata

    def unregister_model(self, model_name: str) -> None:
        """Remove a model registration if it exists."""

        self._models.pop(model_name, None)

    def list_models(self) -> list[str]:
        """Return registered model names in registration order."""

        return list(self._models.keys())

    def get_model(self, model_name: str) -> ModelMetadata | None:
        """Return registered model metadata, or None if missing."""

        return self._models.get(model_name)

    def load_model(self, model_name: str) -> ModelMetadata:
        """Simulate model loading by marking the model as loaded."""

        metadata = self._require_model(model_name)
        metadata.loaded = True
        return metadata

    def unload_model(self, model_name: str) -> ModelMetadata:
        """Simulate model unloading by marking the model as not loaded."""

        metadata = self._require_model(model_name)
        metadata.loaded = False
        return metadata

    def _require_model(self, model_name: str) -> ModelMetadata:
        metadata = self.get_model(model_name)
        if metadata is None:
            raise KeyError(f"Model '{model_name}' is not registered.")

        return metadata
