"""Tests for Sigma Model Manager Phase 2."""

from __future__ import annotations

import pytest

from models import ModelManager


def test_model_manager_registers_and_lists_model_metadata() -> None:
    model_manager = ModelManager()

    metadata = model_manager.register_model(
        model_name="future_language_model",
        model_type="language",
        version="1.0",
        path="models/future_language_model",
    )

    assert model_manager.list_models() == ["future_language_model"]
    assert model_manager.get_model("future_language_model") is metadata
    assert metadata.to_dict() == {
        "name": "future_language_model",
        "type": "language",
        "version": "1.0",
        "loaded": False,
        "path": "models/future_language_model",
    }


def test_model_manager_loads_and_unloads_model_state() -> None:
    model_manager = ModelManager()
    model_manager.register_model("future_language_model", "language", "1.0")

    loaded_metadata = model_manager.load_model("future_language_model")
    assert loaded_metadata.loaded is True

    unloaded_metadata = model_manager.unload_model("future_language_model")
    assert unloaded_metadata.loaded is False


def test_model_manager_unregisters_models() -> None:
    model_manager = ModelManager()

    model_manager.register_model("future_language_model", "language", "1.0")
    model_manager.unregister_model("future_language_model")

    assert model_manager.list_models() == []
    assert model_manager.get_model("future_language_model") is None


def test_model_manager_rejects_loading_unknown_model() -> None:
    model_manager = ModelManager()

    with pytest.raises(KeyError, match="not registered"):
        model_manager.load_model("missing_model")
