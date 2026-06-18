"""Tests for Sigma Language integration with the Kernel event bus."""

from __future__ import annotations

from kernel import SigmaKernel
from language import (
    LANGUAGE_ENTITY_EXTRACTED,
    LANGUAGE_INPUT_RECEIVED,
    LANGUAGE_INTENT_DETECTED,
    LANGUAGE_PROCESSING_COMPLETED,
    LanguageManager,
)
from protocol import PROTOCOL_VERSION


def test_language_processing_publishes_protocol_events() -> None:
    kernel = SigmaKernel()
    manager = LanguageManager(kernel=kernel)
    received_events: list[dict] = []

    for event_name in (
        LANGUAGE_INPUT_RECEIVED,
        LANGUAGE_INTENT_DETECTED,
        LANGUAGE_ENTITY_EXTRACTED,
        LANGUAGE_PROCESSING_COMPLETED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    manager.process("My name is Gurupavan")

    assert [event["event"] for event in received_events] == [
        LANGUAGE_INPUT_RECEIVED,
        LANGUAGE_INTENT_DETECTED,
        LANGUAGE_ENTITY_EXTRACTED,
        LANGUAGE_PROCESSING_COMPLETED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)
    assert received_events[1]["payload"]["intent"] == "STORE_MEMORY"
    assert received_events[2]["payload"]["entity"] == "Gurupavan"
