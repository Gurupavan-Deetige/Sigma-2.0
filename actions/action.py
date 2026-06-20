"""Action models for Sigma Action System Phase 10."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

OPEN_APPLICATION = "OPEN_APPLICATION"
OPEN_FILE = "OPEN_FILE"
OPEN_FOLDER = "OPEN_FOLDER"
OPEN_BROWSER = "OPEN_BROWSER"
CREATE_FOLDER = "CREATE_FOLDER"
MOVE_FILE = "MOVE_FILE"
COPY_FILE = "COPY_FILE"
DELETE_FILE = "DELETE_FILE"
RUN_SCRIPT = "RUN_SCRIPT"

ACTION_STATUS_REQUESTED = "requested"
ACTION_STATUS_VALIDATED = "validated"
ACTION_STATUS_EXECUTED = "executed"
ACTION_STATUS_FAILED = "failed"
ACTION_STATUS_BLOCKED = "blocked"

SECURITY_LEVEL_READ_ONLY = 0
SECURITY_LEVEL_OPEN = 1
SECURITY_LEVEL_MODIFY = 2
SECURITY_LEVEL_TERMINAL = 3

ACTION_SECURITY_LEVELS: dict[str, int] = {
    OPEN_APPLICATION: SECURITY_LEVEL_OPEN,
    OPEN_FILE: SECURITY_LEVEL_OPEN,
    OPEN_FOLDER: SECURITY_LEVEL_OPEN,
    OPEN_BROWSER: SECURITY_LEVEL_OPEN,
    CREATE_FOLDER: SECURITY_LEVEL_MODIFY,
    MOVE_FILE: SECURITY_LEVEL_MODIFY,
    COPY_FILE: SECURITY_LEVEL_MODIFY,
    DELETE_FILE: SECURITY_LEVEL_MODIFY,
    RUN_SCRIPT: SECURITY_LEVEL_TERMINAL,
}

SUPPORTED_ACTIONS: tuple[str, ...] = tuple(ACTION_SECURITY_LEVELS)


@dataclass(frozen=True)
class Action:
    """A requested action with security metadata."""

    action_type: str
    target: str
    payload: dict[str, Any] = field(default_factory=dict)
    action_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.action_type not in SUPPORTED_ACTIONS:
            supported = ", ".join(SUPPORTED_ACTIONS)
            raise ValueError(f"Unsupported action '{self.action_type}'. Supported: {supported}")

        if not isinstance(self.target, str) or not self.target.strip():
            raise ValueError("Action target must not be empty.")

        if not isinstance(self.action_id, str) or not self.action_id.strip():
            raise ValueError("Action ID must not be empty.")

        if not isinstance(self.payload, dict):
            raise ValueError("Action payload must be a dictionary.")

    @property
    def security_level(self) -> int:
        """Return the required security level for this action."""

        return ACTION_SECURITY_LEVELS[self.action_type]

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the action."""

        return {
            "action_id": self.action_id,
            "action_type": self.action_type,
            "target": self.target,
            "payload": self.payload,
            "security_level": self.security_level,
        }


@dataclass(frozen=True)
class ActionResult:
    """Result of validating or executing a Sigma action."""

    action_id: str
    action_type: str
    target: str
    status: str
    message: str
    security_level: int

    def __post_init__(self) -> None:
        if not isinstance(self.action_id, str) or not self.action_id.strip():
            raise ValueError("Action result ID must not be empty.")

        if self.action_type not in SUPPORTED_ACTIONS:
            raise ValueError(f"Unsupported action result type: {self.action_type}")

        if not isinstance(self.target, str) or not self.target.strip():
            raise ValueError("Action result target must not be empty.")

        if self.status not in {
            ACTION_STATUS_REQUESTED,
            ACTION_STATUS_VALIDATED,
            ACTION_STATUS_EXECUTED,
            ACTION_STATUS_FAILED,
            ACTION_STATUS_BLOCKED,
        }:
            raise ValueError(f"Unsupported action status: {self.status}")

        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("Action result message must not be empty.")

    def to_dict(self) -> dict[str, str | int]:
        """Return a dictionary representation of the result."""

        return {
            "action_id": self.action_id,
            "action_type": self.action_type,
            "target": self.target,
            "status": self.status,
            "message": self.message,
            "security_level": self.security_level,
        }
