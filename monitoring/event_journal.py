"""Persistent event journal for Sigma Event Journal Phase 11."""

from __future__ import annotations

from typing import Any

from kernel.event_bus import EventBus
from kernel.kernel import SigmaKernel
from monitoring.event_query import EventQuery
from monitoring.event_store import EventRecord, EventStore
from protocol import DEFAULT_TARGET, ProtocolEvent, create_event, validate_event

EVENT_RECORDED = "EVENT_RECORDED"
EVENT_QUERY = "EVENT_QUERY"

EVENT_JOURNAL_EVENTS: tuple[str, ...] = (
    EVENT_RECORDED,
    EVENT_QUERY,
)


def create_event_journal_event(
    event_name: str,
    payload: dict[str, Any],
    source: str = "EventJournal",
    target: str = DEFAULT_TARGET,
) -> ProtocolEvent:
    """Create a Sigma Protocol event for event journal operations."""

    if event_name not in EVENT_JOURNAL_EVENTS:
        raise ValueError(f"Unknown event journal event '{event_name}'.")

    return create_event(
        event=event_name,
        source=source,
        target=target,
        payload=payload,
    )


class EventJournal:
    """Record and query Sigma Protocol events for audit and replay."""

    def __init__(
        self,
        store: EventStore | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.store = store or EventStore()
        self.kernel = kernel or SigmaKernel()

    def record_event(
        self,
        event: dict[str, Any],
        status: str = "recorded",
    ) -> EventRecord:
        """Validate and persist a Sigma Protocol event."""

        validate_event(event)
        record = EventRecord(
            timestamp=str(event["timestamp"]),
            source=str(event["source"]),
            target=str(event["target"]),
            event=str(event["event"]),
            payload=dict(event["payload"]),
            status=status,
        )
        self.store.store(record)
        self._publish(
            EVENT_RECORDED,
            {
                "record_id": record.record_id,
                "event": record.event,
                "status": record.status,
            },
        )
        return record

    def query_events(self, query: EventQuery | None = None) -> list[EventRecord]:
        """Query persisted event journal records."""

        resolved_query = query or EventQuery()
        records = self.store.query(resolved_query)
        self._publish(
            EVENT_QUERY,
            {
                "query": resolved_query.to_dict(),
                "result_count": len(records),
            },
        )
        return records

    def subscribe_to(self, event_bus: EventBus, event_names: tuple[str, ...]) -> None:
        """Subscribe the journal to specific event names."""

        for event_name in event_names:
            event_bus.register_listener(event_name, self.record_event)

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_event_journal_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)
