"""Conversation manager for Sigma Conversation Layer Phase 8."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from conversation.conversation_events import (
    CONVERSATION_CONTEXT_UPDATED,
    CONVERSATION_ENDED,
    CONVERSATION_MESSAGE_ADDED,
    CONVERSATION_STARTED,
    create_conversation_event,
)
from conversation.conversation_history import ConversationHistory, ConversationMessage
from conversation.conversation_result import ConversationResult
from conversation.conversation_session import SESSION_ACTIVE, ConversationSession
from kernel.kernel import SigmaKernel
from protocol import ProtocolEvent
from response import ResponseManager

OutputFunction = Callable[[str], None]

PROJECT_STATEMENT_PATTERN = re.compile(
    r"\bmy\s+project\s+is\s+(.+)$",
    re.IGNORECASE,
)
PROJECT_QUERY_PATTERN = re.compile(
    r"\bwhat\s+project\s+am\s+i\s+working\s+on\b",
    re.IGNORECASE,
)
VISION_TEXT_QUERY_PATTERN = re.compile(
    r"\bwhat\s+text\s+is\s+in\s+this\s+(image|picture|screenshot)\b",
    re.IGNORECASE,
)
VISION_SCREEN_QUERY_PATTERN = re.compile(
    r"\bwhat\s+is\s+on\s+my\s+screen\b",
    re.IGNORECASE,
)


class ConversationManager:
    """Manage sessions, history, context, and conversation-aware responses."""

    def __init__(
        self,
        history: ConversationHistory | None = None,
        response_manager: ResponseManager | None = None,
        kernel: SigmaKernel | None = None,
        context_window_size: int = 6,
    ) -> None:
        if context_window_size <= 0:
            raise ValueError("Conversation context window size must be positive.")

        self.kernel = kernel or getattr(response_manager, "kernel", None) or SigmaKernel()
        self.history = history or ConversationHistory()
        self.response_manager = response_manager or ResponseManager(kernel=self.kernel)
        self.context_window_size = context_window_size

    def start_session(
        self,
        session_id: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> ConversationSession:
        """Create a conversation session and publish a start event."""

        session = self.history.create_session(session_id=session_id, context=context)
        self._publish(CONVERSATION_STARTED, self._session_payload(session))
        return session

    def get_session(self, session_id: str) -> ConversationSession | None:
        """Return a conversation session by ID."""

        return self.history.get_session(session_id)

    def end_session(self, session_id: str) -> ConversationSession:
        """End a conversation session."""

        session = self.history.end_session(session_id)
        self._publish(CONVERSATION_ENDED, self._session_payload(session))
        return session

    def add_message(
        self,
        session_id: str,
        speaker: str,
        message: str,
        context: dict[str, Any] | None = None,
    ) -> ConversationMessage:
        """Add a message to conversation history."""

        record = self.history.add_message(
            session_id=session_id,
            speaker=speaker,
            message=message,
            context=context,
        )
        self._publish(
            CONVERSATION_MESSAGE_ADDED,
            {
                "session_id": record.session_id,
                "message_id": record.id,
                "speaker": record.speaker,
            },
        )
        return record

    def process_user_message(self, session_id: str, message: str) -> ConversationResult:
        """Process one user message with conversation context."""

        session = self._require_active_session(session_id)
        self.add_message(session_id, "user", message, context=session.context)

        context = dict(session.context)
        response_text, success, context_changed = self._conversation_response(
            message=message,
            context=context,
        )

        if response_text is None:
            response = self.response_manager.respond(message)
            response_text = response.response_text
            success = response.success

        summary = self._build_summary(context)
        if context_changed:
            session = self.update_context(session_id, context, summary=summary)
        else:
            session = self.history.update_context(session_id, context, summary=summary)

        self.add_message(session_id, "sigma", response_text, context=session.context)

        return ConversationResult(
            session_id=session_id,
            user_message=message,
            response_text=response_text,
            state=session.state,
            context=session.context,
            summary=session.summary,
            success=success,
        )

    def update_context(
        self,
        session_id: str,
        context: dict[str, Any],
        summary: str | None = None,
    ) -> ConversationSession:
        """Update conversation context and publish a context event."""

        session = self.history.update_context(session_id, context, summary=summary)
        self._publish(
            CONVERSATION_CONTEXT_UPDATED,
            {
                "session_id": session.id,
                "context": session.context,
                "summary": session.summary,
            },
        )
        return session

    def get_recent_interactions(
        self,
        session_id: str,
        limit: int = 5,
    ) -> list[ConversationMessage]:
        """Return recent conversation messages."""

        return self.history.recent_messages(session_id, limit=limit)

    def get_context_window(self, session_id: str) -> list[dict[str, str]]:
        """Return the configured recent context window."""

        return self.history.context_window(session_id, limit=self.context_window_size)

    def get_summary(self, session_id: str) -> str:
        """Return the current session summary."""

        session = self.history.get_session(session_id)
        return "" if session is None else session.summary

    def _conversation_response(
        self,
        message: str,
        context: dict[str, Any],
    ) -> tuple[str | None, bool, bool]:
        project_statement = PROJECT_STATEMENT_PATTERN.search(message.strip())
        if project_statement is not None:
            project_name = project_statement.group(1).strip(" .?!,;:")
            context["project"] = project_name
            context["last_entity"] = project_name
            context["last_entity_type"] = "project"
            return f"I have noted that your project is {project_name}.", True, True

        if PROJECT_QUERY_PATTERN.search(message.strip()) is not None:
            project_name = str(context.get("project", "")).strip()
            if project_name:
                return f"You are working on {project_name}.", True, False
            return "I do not know which project you are working on yet.", False, False

        if VISION_TEXT_QUERY_PATTERN.search(message.strip()) is not None:
            vision_text = str(context.get("vision_text", "")).strip()
            if vision_text:
                return f"The image contains the text: {vision_text}.", True, False
            return "I do not have image text yet.", False, False

        if VISION_SCREEN_QUERY_PATTERN.search(message.strip()) is not None:
            screen_text = str(context.get("vision_text", "")).strip()
            screen_objects = _format_vision_objects(context.get("vision_objects", []))
            if screen_text and screen_objects:
                return (
                    f"I can see {screen_objects}, and the visible text is: {screen_text}.",
                    True,
                    False,
                )
            if screen_text:
                return f"I can see text on the screen: {screen_text}.", True, False
            if screen_objects:
                return f"I can see {screen_objects}.", True, False
            return "I do not have screen context yet.", False, False

        return None, False, False

    def _require_active_session(self, session_id: str) -> ConversationSession:
        session = self.history.get_session(session_id)
        if session is None:
            raise KeyError(f"Conversation session '{session_id}' is not stored.")

        if session.state != SESSION_ACTIVE:
            raise ValueError(f"Conversation session '{session_id}' is not active.")

        return session

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_conversation_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _session_payload(session: ConversationSession) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "state": session.state,
            "summary": session.summary,
        }

    @staticmethod
    def _build_summary(context: dict[str, Any]) -> str:
        project = str(context.get("project", "")).strip()
        if project:
            return f"User is working on {project}."

        return ""


def run_conversation_demo(
    conversation_manager: ConversationManager | None = None,
    output: OutputFunction = print,
) -> list[ConversationResult]:
    """Run the Phase 8 conversation context demo."""

    manager = conversation_manager or ConversationManager()
    session = manager.start_session()
    results = [
        manager.process_user_message(session.id, "My project is Sigma"),
        manager.process_user_message(session.id, "What project am I working on?"),
    ]

    for result in results:
        output(result.response_text)

    return results


def _format_vision_objects(value: Any) -> str:
    if not isinstance(value, list):
        return ""

    objects = [str(item).strip() for item in value if str(item).strip()]
    if not objects:
        return ""

    if len(objects) == 1:
        return objects[0]

    if len(objects) == 2:
        return f"{objects[0]} and {objects[1]}"

    return ", ".join(objects[:-1]) + f", and {objects[-1]}"
