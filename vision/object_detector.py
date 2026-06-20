"""Object detection adapters for the Sigma Vision System."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from vision.provider_base import ObjectDetectionProvider, StandardImage


@dataclass(frozen=True)
class DetectedObject:
    """A detected object with confidence and optional metadata."""

    name: str
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Detected object name must not be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Detected object confidence must be between 0.0 and 1.0.")

        if not isinstance(self.metadata, dict):
            raise ValueError("Detected object metadata must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the object."""

        return {
            "name": self.name,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


class MockObjectDetectionProvider(ObjectDetectionProvider):
    """Dependency-free object detector for offline Phase 15 tests."""

    provider_name = "mock-object-detector"

    def __init__(
        self,
        objects_by_source: dict[str, list[str | dict[str, Any] | DetectedObject]] | None = None,
        default_objects: list[str | dict[str, Any] | DetectedObject] | None = None,
        confidence: float = 1.0,
    ) -> None:
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("Object detector confidence must be between 0.0 and 1.0.")

        self.objects_by_source = objects_by_source or {}
        self.default_objects = default_objects or []
        self.confidence = confidence

    def detect(self, image: StandardImage) -> list[DetectedObject]:
        """Return detected objects from metadata, mapping, or defaults."""

        metadata_objects = image.metadata.get("objects")
        if isinstance(metadata_objects, list):
            return [_coerce_object(item, self.confidence) for item in metadata_objects]

        configured_objects = self.objects_by_source.get(image.source, self.default_objects)
        return [_coerce_object(item, self.confidence) for item in configured_objects]


class ObjectDetector:
    """Facade used by VisionManager for object detection."""

    def __init__(self, provider: ObjectDetectionProvider | None = None) -> None:
        self.provider = provider or MockObjectDetectionProvider()

    @property
    def provider_name(self) -> str:
        """Return the active object detector provider name."""

        return self.provider.provider_name

    @property
    def confidence(self) -> float:
        """Return the active object detector confidence."""

        return float(getattr(self.provider, "confidence", 1.0))

    def detect(self, image: StandardImage) -> list[DetectedObject]:
        """Detect objects in an image."""

        return [_coerce_object(item, self.confidence) for item in self.provider.detect(image)]


def _coerce_object(item: str | dict[str, Any] | DetectedObject, confidence: float) -> DetectedObject:
    if isinstance(item, DetectedObject):
        return item

    if isinstance(item, str):
        return DetectedObject(name=item, confidence=confidence)

    if isinstance(item, dict):
        name = item.get("name")
        if not isinstance(name, str):
            raise ValueError("Detected object mapping must include a string name.")

        item_confidence = item.get("confidence", confidence)
        metadata = item.get("metadata", {})
        if not isinstance(metadata, dict):
            raise ValueError("Detected object mapping metadata must be a dictionary.")

        return DetectedObject(
            name=name,
            confidence=float(item_confidence),
            metadata=metadata,
        )

    raise ValueError("Unsupported detected object value.")
