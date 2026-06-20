"""Sandbox validation for Sigma Action System Phase 10."""

from __future__ import annotations

from dataclasses import dataclass

from actions.action import (
    SECURITY_LEVEL_MODIFY,
    SECURITY_LEVEL_TERMINAL,
    Action,
)


@dataclass(frozen=True)
class SandboxDecision:
    """Decision returned by the action sandbox."""

    allowed: bool
    security_level: int
    reason: str

    def to_dict(self) -> dict[str, str | int | bool]:
        """Return a dictionary representation of the sandbox decision."""

        return {
            "allowed": self.allowed,
            "security_level": self.security_level,
            "reason": self.reason,
        }


class Sandbox:
    """Validate actions before execution is simulated."""

    def validate(
        self,
        action: Action,
        confirmed: bool = False,
        approved: bool = False,
    ) -> SandboxDecision:
        """Return whether an action is allowed under current safety rules."""

        level = action.security_level
        if level >= SECURITY_LEVEL_TERMINAL and not approved:
            return SandboxDecision(
                allowed=False,
                security_level=level,
                reason="Level 3 action requires explicit approval.",
            )

        if level >= SECURITY_LEVEL_MODIFY and not confirmed:
            return SandboxDecision(
                allowed=False,
                security_level=level,
                reason="Level 2 file modification action requires confirmation.",
            )

        return SandboxDecision(
            allowed=True,
            security_level=level,
            reason="Action validated by sandbox.",
        )
