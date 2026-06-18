"""Tests for the Sigma Phase 1 module manager."""

from __future__ import annotations

from kernel.module_manager import ModuleManager


def test_module_manager_registers_and_lists_modules() -> None:
    module_manager = ModuleManager()

    module_manager.register_module("Logger")
    module_manager.register_module("Memory")

    assert module_manager.list_modules() == ["Logger", "Memory"]
    assert module_manager.get_module("Logger") == "Logger"


def test_module_manager_stores_module_instances() -> None:
    module_manager = ModuleManager()
    module = object()

    module_manager.register_module("LoggerModule", module)

    assert module_manager.get_module("LoggerModule") is module


def test_module_manager_unregisters_modules() -> None:
    module_manager = ModuleManager()

    module_manager.register_module("Logger")
    module_manager.unregister_module("Logger")

    assert module_manager.list_modules() == []
    assert module_manager.get_module("Logger") is None
