"""Sandboxed action executor for Sigma Action System Phase 10."""

from __future__ import annotations

from actions.action import ACTION_STATUS_EXECUTED, Action, ActionResult
from actions.sandbox import SandboxDecision


class ActionExecutor:
    """Execute actions through a safe simulation boundary."""

    def execute(self, action: Action, decision: SandboxDecision) -> ActionResult:
        """Simulate action execution after sandbox validation."""

        if not decision.allowed:
            raise PermissionError(decision.reason)

        return ActionResult(
            action_id=action.action_id,
            action_type=action.action_type,
            target=action.target,
            status=ACTION_STATUS_EXECUTED,
            message=f"Simulated execution for {action.action_type}: {action.target}",
            security_level=action.security_level,
        )
