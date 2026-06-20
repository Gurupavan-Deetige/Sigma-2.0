"""Tests for Sigma Event Journal."""

from __future__ import annotations

import pytest

from kernel import SigmaKernel
from monitoring import (
    EVENT_QUERY,
    EVENT_RECORDED,
    EventJournal,
    EventQuery,
    EventStore,
    create_event_journal_event,
)
from protocol import PROTOCOL_VERSION, create_event, validate_event


def test_event_journal_records_and_queries_protocol_events(tmp_path) -> None:
    journal = EventJournal(store=EventStore(tmp_path / "sigma_events.db"))
    event = create_event(
        event="TEST_EVENT",
        source="Test",
        target="Journal",
        payload={"value": 1},
    )

    record = journal.record_event(event)
    records = journal.query_events(EventQuery(event_name="TEST_EVENT"))

    assert record.event == "TEST_EVENT"
    assert len(records) == 1
    assert records[0].payload == {"value": 1}


def test_event_journal_publishes_kernel_events(tmp_path) -> None:
    kernel = SigmaKernel()
    journal = EventJournal(
        store=EventStore(tmp_path / "sigma_events.db"),
        kernel=kernel,
    )
    received_events: list[dict] = []

    for event_name in (EVENT_RECORDED, EVENT_QUERY):
        kernel.event_bus.register_listener(event_name, received_events.append)

    journal.record_event(create_event(event="TEST_EVENT", source="Test"))
    journal.query_events()

    assert [event["event"] for event in received_events] == [
        EVENT_RECORDED,
        EVENT_QUERY,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_event_journal_event_helper_is_protocol_compliant() -> None:
    event = create_event_journal_event(
        EVENT_RECORDED,
        payload={"record_id": "record-1"},
    )

    assert validate_event(event) is True


def test_event_journal_event_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown event journal event"):
        create_event_journal_event("EVENT_UNKNOWN", payload={})
