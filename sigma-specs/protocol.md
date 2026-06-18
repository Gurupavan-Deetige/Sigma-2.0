# Sigma Protocol

## Purpose

The Sigma Protocol defines the standard communication envelope used by Sigma
modules. Phase 2 introduces the first protocol version for kernel events.

## Phase 2 Scope

Phase 2 implements protocol-compliant event creation and validation. The Kernel
now publishes protocol events through the Event Bus.

## Event Format

All events must use this dictionary shape:

```json
{
  "version": "1.0",
  "event": "SYSTEM_START",
  "source": "Kernel",
  "target": "LoggerModule",
  "timestamp": "ISO8601",
  "payload": {}
}
```

## Fields

- `version`: Protocol version string. Current version: `1.0`.
- `event`: Event name, such as `SYSTEM_START`.
- `source`: Module or system that created the event.
- `target`: Intended receiver. Use `Broadcast` for general events.
- `timestamp`: ISO8601 timestamp generated when the event is created.
- `payload`: Event data dictionary. It must exist, even when empty.

## Validation Rules

The protocol validator rejects events when:

- The event is not a dictionary.
- Any required field is missing.
- `version`, `event`, `source`, `target`, or `timestamp` is not a non-empty
  string.
- `version` is unsupported.
- `timestamp` is not ISO8601 formatted.
- `payload` is missing or is not a dictionary.

Invalid events are rejected before the Kernel publishes them to the Event Bus.

## Versioning Rules

- Current supported version: `1.0`.
- New protocol versions must be added explicitly to the supported versions list.
- Breaking event format changes require a new version.
- Version behavior changes must be recorded in `decisions.md`.

## Initial Constraints

- Protocol messages should be explicit and typed.
- Module boundaries should be stable before cross-system behavior is added.
- Future protocol changes should be recorded in `decisions.md`.
- Private user data should never be exposed across boundaries without a clear
  reason and a documented permission model.

## Future Topics

- Event types
- Request and response schemas
- Error contracts
- Permissions and trust boundaries
