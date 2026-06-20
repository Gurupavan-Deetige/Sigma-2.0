"""Vision processing results for the Sigma Vision System."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class VisionResult:
    """Result returned after processing a vision input."""

    text: str
    objects: list[str]
    confidence: float
    provider: str
    processing_time: float
    response: str = ""
    success: bool = True
    data: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.text, str):
            raise ValueError("Vision result text must be a string.")

        if not isinstance(self.objects, list) or not all(
            isinstance(item, str) for item in self.objects
        ):
            raise ValueError("Vision result objects must be a list of strings.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Vision confidence must be between 0.0 and 1.0.")

        if not isinstance(self.provider, str) or not self.provider.strip():
            raise ValueError("Vision provider must not be empty.")

        if self.processing_time < 0:
            raise ValueError("Vision processing_time must not be negative.")

        if not isinstance(self.response, str):
            raise ValueError("Vision response must be a string.")

        if not isinstance(self.success, bool):
            raise ValueError("Vision success must be a boolean.")

        if not isinstance(self.data, dict):
            raise ValueError("Vision data must be a dictionary.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the vision result."""

        return {
            "text": self.text,
            "objects": self.objects,
            "confidence": self.confidence,
            "provider": self.provider,
            "processing_time": self.processing_time,
            "response": self.response,
            "success": self.success,
            "data": self.data,
        }
