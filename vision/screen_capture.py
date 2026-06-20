"""Screen capture adapters for the Sigma Vision System."""

from __future__ import annotations

from typing import Any

from vision.provider_base import ScreenCaptureProvider, StandardImage

MOCK_SCREEN_BYTES = b"\x89PNG\r\n\x1a\nmock-screen"


class MockScreenCaptureProvider(ScreenCaptureProvider):
    """Dependency-free screen capture provider for offline tests."""

    provider_name = "mock-screen-capture"

    def __init__(
        self,
        text: str = "",
        objects: list[str | dict[str, Any]] | None = None,
    ) -> None:
        self.text = text
        self.objects = objects or []

    def capture(self) -> StandardImage:
        """Return a mock screen image."""

        return StandardImage(
            source="screen",
            image_format="PNG",
            data=MOCK_SCREEN_BYTES,
            metadata={
                "text": self.text,
                "objects": self.objects,
                "capture_type": "screen",
            },
        )


class ScreenCapture:
    """Facade used by VisionManager for screen capture."""

    def __init__(
        self,
        provider: ScreenCaptureProvider | None = None,
        approval_required: bool = True,
    ) -> None:
        self.provider = provider or MockScreenCaptureProvider()
        self.approval_required = approval_required

    @property
    def provider_name(self) -> str:
        """Return the active screen capture provider name."""

        return self.provider.provider_name

    def capture(self, approved: bool = False) -> StandardImage:
        """Capture the screen when approval requirements are satisfied."""

        if self.approval_required and not approved:
            raise PermissionError("Screen capture requires approval.")

        return self.provider.capture()
