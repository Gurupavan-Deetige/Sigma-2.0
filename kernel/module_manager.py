"""Module tracking for Sigma 2.0 Phase 1."""

from __future__ import annotations

from typing import Any


class ModuleManager:
    """Register, retrieve, list, and unregister Sigma modules."""

    def __init__(self) -> None:
        self._modules: dict[str, Any] = {}

    def register_module(self, name: str, module: Any | None = None) -> None:
        """Register a module by name.

        If no module object is supplied, the name itself is stored as a simple
        placeholder. This keeps Phase 1 compatible with register_module("Logger")
        while allowing future modules to store concrete instances.
        """

        self._validate_module_name(name)
        self._modules[name] = module if module is not None else name

    def unregister_module(self, name: str) -> None:
        """Remove a module registration if it exists."""

        self._validate_module_name(name)
        self._modules.pop(name, None)

    def list_modules(self) -> list[str]:
        """Return registered module names in registration order."""

        return list(self._modules.keys())

    def get_module(self, name: str) -> Any | None:
        """Return a registered module by name, or None if missing."""

        self._validate_module_name(name)
        return self._modules.get(name)

    @staticmethod
    def _validate_module_name(name: str) -> None:
        if not name:
            raise ValueError("Module name must not be empty.")
