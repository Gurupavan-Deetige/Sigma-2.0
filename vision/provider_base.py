"""Provider interfaces and image model for the Sigma Vision System."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

SUPPORTED_IMAGE_FORMATS: tuple[str, ...] = ("PNG", "JPG", "JPEG", "BMP")


@dataclass(frozen=True)
class StandardImage:
    """Dependency-free image container used by Phase 15 providers."""

    source: str
    image_format: str
    data: bytes
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Image source must not be empty.")

        if self.image_format.upper() not in SUPPORTED_IMAGE_FORMATS:
            valid = ", ".join(SUPPORTED_IMAGE_FORMATS)
            raise ValueError(f"Unsupported image format '{self.image_format}'. Valid: {valid}.")

        if not isinstance(self.data, bytes) or not self.data:
            raise ValueError("Image data must not be empty bytes.")

        if not isinstance(self.metadata, dict):
            raise ValueError("Image metadata must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a serializable image summary without raw bytes."""

        return {
            "source": self.source,
            "image_format": self.image_format.upper(),
            "size_bytes": len(self.data),
            "metadata": self.metadata,
        }


class OCRProvider(ABC):
    """Base interface for pluggable OCR providers."""

    provider_name = "base-ocr"
    confidence = 1.0

    @abstractmethod
    def extract_text(self, image: StandardImage) -> str:
        """Extract text from an image."""


class ObjectDetectionProvider(ABC):
    """Base interface for pluggable object detection providers."""

    provider_name = "base-object-detector"
    confidence = 1.0

    @abstractmethod
    def detect(self, image: StandardImage) -> list[Any]:
        """Detect objects in an image."""


class ScreenCaptureProvider(ABC):
    """Base interface for pluggable screen capture providers."""

    provider_name = "base-screen-capture"

    @abstractmethod
    def capture(self) -> StandardImage:
        """Capture the current screen."""
