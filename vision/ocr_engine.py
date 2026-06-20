"""OCR engine adapters for the Sigma Vision System."""

from __future__ import annotations

from vision.provider_base import OCRProvider, StandardImage


class MockOCRProvider(OCRProvider):
    """Dependency-free OCR provider for offline Phase 15 tests."""

    provider_name = "mock-ocr"

    def __init__(
        self,
        text_by_source: dict[str, str] | None = None,
        default_text: str = "",
        confidence: float = 1.0,
    ) -> None:
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("OCR confidence must be between 0.0 and 1.0.")

        self.text_by_source = text_by_source or {}
        self.default_text = default_text
        self.confidence = confidence

    def extract_text(self, image: StandardImage) -> str:
        """Return mapped text, image metadata text, or a default string."""

        metadata_text = image.metadata.get("text")
        if isinstance(metadata_text, str):
            return metadata_text.strip()

        return self.text_by_source.get(image.source, self.default_text).strip()


class OCREngine:
    """Facade used by VisionManager for text extraction."""

    def __init__(self, provider: OCRProvider | None = None) -> None:
        self.provider = provider or MockOCRProvider()

    @property
    def provider_name(self) -> str:
        """Return the active OCR provider name."""

        return self.provider.provider_name

    @property
    def confidence(self) -> float:
        """Return the active OCR provider confidence."""

        return float(getattr(self.provider, "confidence", 1.0))

    def extract_text(self, image: StandardImage) -> str:
        """Extract text from an image."""

        return self.provider.extract_text(image)
