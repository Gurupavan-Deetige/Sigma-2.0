"""Image loading for the Sigma Vision System."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from vision.provider_base import SUPPORTED_IMAGE_FORMATS, StandardImage

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8\xff"
BMP_SIGNATURE = b"BM"


class ImageLoader:
    """Load supported image inputs into a StandardImage."""

    def load(
        self,
        image_source: str | Path | bytes | bytearray | StandardImage | dict[str, Any],
        image_format: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> StandardImage:
        """Load PNG, JPG, JPEG, or BMP image data."""

        if isinstance(image_source, StandardImage):
            return image_source

        if isinstance(image_source, dict):
            return self._load_from_mapping(image_source, image_format, metadata)

        if isinstance(image_source, bytes | bytearray):
            data = bytes(image_source)
            return StandardImage(
                source="memory",
                image_format=self._resolve_format(data, image_format=image_format),
                data=data,
                metadata=metadata or {},
            )

        path = Path(image_source)
        if not path.exists():
            raise FileNotFoundError(f"Image file '{path}' does not exist.")

        if not path.is_file():
            raise ValueError(f"Image source '{path}' is not a file.")

        data = path.read_bytes()
        return StandardImage(
            source=str(path),
            image_format=self._resolve_format(
                data,
                image_format=image_format or path.suffix.lstrip("."),
            ),
            data=data,
            metadata=metadata or {},
        )

    def _load_from_mapping(
        self,
        image_source: dict[str, Any],
        image_format: str | None,
        metadata: dict[str, Any] | None,
    ) -> StandardImage:
        data = image_source.get("data")
        if not isinstance(data, bytes | bytearray):
            raise ValueError("Image mapping must include bytes in the 'data' field.")

        source = image_source.get("source", "memory")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("Image mapping source must be a non-empty string.")

        merged_metadata: dict[str, Any] = {}
        mapping_metadata = image_source.get("metadata", {})
        if mapping_metadata is not None:
            if not isinstance(mapping_metadata, dict):
                raise ValueError("Image mapping metadata must be a dictionary.")
            merged_metadata.update(mapping_metadata)
        if metadata is not None:
            merged_metadata.update(metadata)

        return StandardImage(
            source=source,
            image_format=self._resolve_format(
                bytes(data),
                image_format=image_format or image_source.get("image_format"),
            ),
            data=bytes(data),
            metadata=merged_metadata,
        )

    def _resolve_format(self, data: bytes, image_format: Any = None) -> str:
        if not data:
            raise ValueError("Image data must not be empty.")

        if image_format:
            resolved = str(image_format).upper()
            if resolved in SUPPORTED_IMAGE_FORMATS:
                return resolved
            raise ValueError(f"Unsupported image format '{image_format}'.")

        if data.startswith(PNG_SIGNATURE):
            return "PNG"
        if data.startswith(JPEG_SIGNATURE):
            return "JPG"
        if data.startswith(BMP_SIGNATURE):
            return "BMP"

        raise ValueError("Unable to determine supported image format.")
