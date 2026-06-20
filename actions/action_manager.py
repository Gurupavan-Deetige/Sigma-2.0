"""Action manager for Sigma Action System Phase 10."""

from __future__ import annotations

from typing import Any

from actions.action import (
    ACTION_STATUS_BLOCKED,
    ACTION_STATUS_FAILED,
    Action,
    ActionResult,
)
from actions.action_events import (
    ACTION_BLOCKED,
    ACTION_EXECUTED,
    ACTION_FAILED,
    ACTION_REQUESTED,
    ACTION_VALIDATED,
    create_action_event,
)
from actions.action_executor import ActionExecutor
from actions.sandbox import Sandbox
from kernel.kernel import SigmaKernel
from protocol import ProtocolEvent


class ActionManager:
    """Validate and safely execute Sigma actions through the sandbox."""

    def __init__(
        self,
        sandbox: Sandbox | None = None,
        executor: ActionExecutor | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.sandbox = sandbox or Sandbox()
        self.executor = executor or ActionExecutor()
        self.kernel = kernel or SigmaKernel()
        self._results: list[ActionResult] = []

    def request_action(
        self,
        action_type: str,
        target: str,
        payload: dict[str, Any] | None = None,
        confirmed: bool = False,
        approved: bool = False,
    ) -> ActionResult:
        """Request, validate, and safely execute or block an action."""

        action = Action(action_type=action_type, target=target, payload=payload or {})
        self._publish(ACTION_REQUESTED, action.to_dict())

        decision = self.sandbox.validate(
            action,
            confirmed=confirmed,
            approved=approved,
        )
        validation_payload = action.to_dict()
        validation_payload["decision"] = decision.to_dict()
        self._publish(ACTION_VALIDATED, validation_payload)

        if not decision.allowed:
            result = ActionResult(
                action_id=action.action_id,
                action_type=action.action_type,
                target=action.target,
                status=ACTION_STATUS_BLOCKED,
                message=decision.reason,
                security_level=action.security_level,
            )
            self._results.append(result)
            self._publish(ACTION_BLOCKED, result.to_dict())
            return result

        try:
            result = self.executor.execute(action, decision)
        except Exception as exc:
            result = ActionResult(
                action_id=action.action_id,
                action_type=action.action_type,
                target=action.target,
                status=ACTION_STATUS_FAILED,
                message=str(exc),
                security_level=action.security_level,
            )
            self._results.append(result)
            self._publish(ACTION_FAILED, result.to_dict())
            return result

        self._results.append(result)
        self._publish(ACTION_EXECUTED, result.to_dict())
        return result

    def list_results(self) -> list[ActionResult]:
        """Return action results produced during this manager lifetime."""

        return list(self._results)

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_action_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)
