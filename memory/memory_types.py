"""Memory type definitions for Sigma Memory Kit Phase 3."""

from __future__ import annotations

from enum import Enum


class MemoryType(str, Enum):
    """Supported memory storage types."""

    STM = "STM"
    LTM = "LTM"
