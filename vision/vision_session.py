"""Vision session model for the Sigma Vision System."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

VISION_SESSION_ACTIVE = "active"
VISION_SESSION_COMPLETED_STATUS = "completed"
VISION_SESSION_ERROR_STATUS = "error"
VISION_SESSION_STATUSES: tuple[str, ...] = (
    VISION_SESSION_ACTIVE,
    VISION_SESSION_COMPLETED_STATUS,
    VISION_SESSION_ERROR_STATUS,
)


def current_timestamp() -> str:
    """Return the current UTC timestamp in ISO8601 format."""

    return datetime.now(timezone.utc).isoformat()


@dataclass
class VisionSession:
    """State stored for a vision processing session."""

    session_id: str
    timestamp: str = field(default_factory=current_timestamp)
    image_source: str = ""
    ocr_result: str = ""
    objects_detected: list[str] = field(default_factory=list)
    processing_time: float = 0.0
    status: str = VISION_SESSION_ACTIVE

    @classmethod
    def create(cls, session_id: str | None = None) -> "VisionSession":
        """Create a new active vision session."""

        return cls(session_id=session_id or str(uuid4()))

    def record_image(self, image_source: str) -> None:
        """Store the current image source."""

        _validate_optional_text("Vision image_source", image_source)
        self.image_source = image_source

    def record_ocr(self, text: str) -> None:
        """Store OCR text."""

        _validate_optional_text("Vision ocr_result", text)
        self.ocr_result = text

    def record_objects(self, objects: list[str]) -> None:
        """Store detected object names."""

        if not isinstance(objects, list) or not all(isinstance(item, str) for item in objects):
            raise ValueError("Vision objects_detected must be a list of strings.")

        self.objects_detected = list(objects)

    def complete(self, processing_time: float) -> None:
        """Mark the session as completed."""

        _validate_processing_time(processing_time)
        self.processing_time = processing_time
        self.status = VISION_SESSION_COMPLETED_STATUS

    def fail(self, error: str, processing_time: float) -> None:
        """Mark the session as failed and store error text."""

        _validate_optional_text("Vision error", error)
        _validate_processing_time(processing_time)
        self.ocr_result = error
        self.processing_time = processing_time
        self.status = VISION_SESSION_ERROR_STATUS

    def __post_init__(self) -> None:
        _validate_required_text("Vision session_id", self.session_id)
        _validate_required_text("Vision timestamp", self.timestamp)
        _validate_optional_text("Vision image_source", self.image_source)
        _validate_optional_text("Vision ocr_result", self.ocr_result)
        self.record_objects(self.objects_detected)
        _validate_processing_time(self.processing_time)

        if self.status not in VISION_SESSION_STATUSES:
            valid = ", ".join(VISION_SESSION_STATUSES)
            raise ValueError(f"Vision session status must be one of: {valid}.")

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the vision session."""

        return {
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "image_source": self.image_source,
            "ocr_result": self.ocr_result,
            "objects_detected": self.objects_detected,
            "processing_time": self.processing_time,
            "status": self.status,
        }


def _validate_required_text(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")


def _validate_optional_text(field_name: str, value: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")


def _validate_processing_time(processing_time: float) -> None:
    if processing_time < 0:
        raise ValueError("Vision processing_time must not be negative.")
