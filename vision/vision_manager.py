"""Vision manager for Sigma Vision System Phase 15."""

from __future__ import annotations

from time import perf_counter
from typing import Any

from conversation import ConversationManager
from kernel.kernel import SigmaKernel
from knowledge import KnowledgeManager
from memory import MemoryManager, MemoryType
from protocol import ProtocolEvent
from response import ResponseManager
from vision.image_loader import ImageLoader
from vision.object_detector import DetectedObject, ObjectDetector
from vision.ocr_engine import OCREngine
from vision.provider_base import StandardImage
from vision.screen_capture import ScreenCapture
from vision.vision_events import (
    VISION_CONTEXT_CREATED,
    VISION_ERROR,
    VISION_IMAGE_RECEIVED,
    VISION_OBJECTS_DETECTED,
    VISION_SCREEN_CAPTURED,
    VISION_SESSION_COMPLETED,
    VISION_SESSION_STARTED,
    VISION_TEXT_EXTRACTED,
    create_vision_event,
)
from vision.vision_result import VisionResult
from vision.vision_session import (
    VISION_SESSION_ACTIVE,
    VisionSession,
)

IS_A_RELATION = "IS_A"
DETECTED_OBJECT_ENTITY = "DetectedObject"


class VisionManager:
    """Coordinate vision input through Sigma's existing intelligence stack."""

    def __init__(
        self,
        image_loader: ImageLoader | None = None,
        screen_capture: ScreenCapture | None = None,
        ocr_engine: OCREngine | None = None,
        object_detector: ObjectDetector | None = None,
        conversation_manager: ConversationManager | None = None,
        response_manager: ResponseManager | None = None,
        memory_manager: MemoryManager | None = None,
        knowledge_manager: KnowledgeManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.kernel = (
            kernel
            or getattr(conversation_manager, "kernel", None)
            or getattr(response_manager, "kernel", None)
            or SigmaKernel()
        )
        self.image_loader = image_loader or ImageLoader()
        self.screen_capture = screen_capture or ScreenCapture()
        self.ocr_engine = ocr_engine or OCREngine()
        self.object_detector = object_detector or ObjectDetector()
        self.conversation_manager = conversation_manager or ConversationManager(
            response_manager=response_manager,
            kernel=self.kernel,
        )
        self.memory_manager = (
            memory_manager
            or getattr(response_manager, "memory_manager", None)
            or getattr(self.conversation_manager.response_manager, "memory_manager", None)
        )
        self.knowledge_manager = (
            knowledge_manager
            or getattr(response_manager, "knowledge_manager", None)
            or getattr(self.conversation_manager.response_manager, "knowledge_manager", None)
        )
        self._sessions: dict[str, VisionSession] = {}

    def start_session(self, session_id: str | None = None) -> VisionSession:
        """Start a vision session and its matching conversation session."""

        session = VisionSession.create(session_id=session_id)
        if session.session_id in self._sessions:
            raise ValueError(f"Vision session '{session.session_id}' already exists.")

        if self.conversation_manager.get_session(session.session_id) is None:
            self.conversation_manager.start_session(session_id=session.session_id)

        self._sessions[session.session_id] = session
        self._publish(VISION_SESSION_STARTED, session.to_dict())
        return session

    def get_session(self, session_id: str) -> VisionSession | None:
        """Return a vision session by ID."""

        return self._sessions.get(session_id)

    def process_image(
        self,
        image_source: str | bytes | bytearray | StandardImage | dict[str, Any],
        session_id: str | None = None,
        user_prompt: str | None = None,
        remember: bool = False,
        store_knowledge: bool = False,
    ) -> VisionResult:
        """Load and analyze an image, then forward context through Sigma."""

        session = self._session_for_turn(session_id)
        started_at = perf_counter()

        try:
            image = self.image_loader.load(image_source)
            return self._analyze_image(
                image=image,
                session=session,
                started_at=started_at,
                user_prompt=user_prompt,
                remember=remember,
                store_knowledge=store_knowledge,
                screen_capture=False,
            )
        except Exception as exc:
            self._fail_session(session, started_at, exc)
            raise

    def process_screen(
        self,
        session_id: str | None = None,
        user_prompt: str = "What is on my screen?",
        approved: bool = False,
        remember: bool = False,
        store_knowledge: bool = False,
    ) -> VisionResult:
        """Capture and analyze the screen after approval."""

        session = self._session_for_turn(session_id)
        started_at = perf_counter()

        try:
            image = self.screen_capture.capture(approved=approved)
            self._publish(
                VISION_SCREEN_CAPTURED,
                {
                    "session_id": session.session_id,
                    "image_source": image.source,
                    "provider": self.screen_capture.provider_name,
                },
            )
            return self._analyze_image(
                image=image,
                session=session,
                started_at=started_at,
                user_prompt=user_prompt,
                remember=remember,
                store_knowledge=store_knowledge,
                screen_capture=True,
            )
        except Exception as exc:
            self._fail_session(session, started_at, exc)
            raise

    def _analyze_image(
        self,
        image: StandardImage,
        session: VisionSession,
        started_at: float,
        user_prompt: str | None,
        remember: bool,
        store_knowledge: bool,
        screen_capture: bool,
    ) -> VisionResult:
        session.record_image(image.source)
        self._publish(
            VISION_IMAGE_RECEIVED,
            {
                "session_id": session.session_id,
                "image": image.to_dict(),
                "screen_capture": screen_capture,
            },
        )

        ocr_text = self.ocr_engine.extract_text(image)
        session.record_ocr(ocr_text)
        self._publish(
            VISION_TEXT_EXTRACTED,
            {
                "session_id": session.session_id,
                "text": ocr_text,
                "provider": self.ocr_engine.provider_name,
                "confidence": self.ocr_engine.confidence,
            },
        )

        detected_objects = self.object_detector.detect(image)
        object_names = [detected.name for detected in detected_objects]
        session.record_objects(object_names)
        self._publish(
            VISION_OBJECTS_DETECTED,
            {
                "session_id": session.session_id,
                "objects": [detected.to_dict() for detected in detected_objects],
                "provider": self.object_detector.provider_name,
                "confidence": self.object_detector.confidence,
            },
        )

        context = self._create_context(
            session_id=session.session_id,
            image=image,
            ocr_text=ocr_text,
            detected_objects=detected_objects,
            screen_capture=screen_capture,
        )
        self._publish(
            VISION_CONTEXT_CREATED,
            {
                "session_id": session.session_id,
                "context": context,
            },
        )

        if remember:
            self._store_observation(ocr_text, object_names)

        if store_knowledge:
            self._store_detected_object_knowledge(detected_objects)

        response_text = self._forward_to_sigma(
            session_id=session.session_id,
            ocr_text=ocr_text,
            user_prompt=user_prompt,
        )
        processing_time = perf_counter() - started_at
        session.complete(processing_time)
        self._publish(VISION_SESSION_COMPLETED, session.to_dict())

        return VisionResult(
            text=ocr_text,
            objects=object_names,
            confidence=min(self.ocr_engine.confidence, self.object_detector.confidence),
            provider=self.provider,
            processing_time=processing_time,
            response=response_text,
            success=True,
            data={
                "session_id": session.session_id,
                "image_source": image.source,
                "screen_capture": screen_capture,
            },
        )

    def _create_context(
        self,
        session_id: str,
        image: StandardImage,
        ocr_text: str,
        detected_objects: list[DetectedObject],
        screen_capture: bool,
    ) -> dict[str, Any]:
        session = self.conversation_manager.get_session(session_id)
        context = dict(session.context) if session is not None else {}
        context.update(
            {
                "vision_image_source": image.source,
                "vision_text": ocr_text,
                "vision_objects": [detected.name for detected in detected_objects],
                "vision_screen_capture": screen_capture,
            }
        )
        self.conversation_manager.update_context(
            session_id,
            context,
            summary=self._vision_summary(ocr_text, detected_objects),
        )
        return context

    def _forward_to_sigma(
        self,
        session_id: str,
        ocr_text: str,
        user_prompt: str | None,
    ) -> str:
        if user_prompt is not None and user_prompt.strip():
            result = self.conversation_manager.process_user_message(
                session_id,
                user_prompt.strip(),
            )
            return result.response_text

        if ocr_text.strip():
            result = self.conversation_manager.process_user_message(
                session_id,
                ocr_text.strip(),
            )
            return result.response_text

        return ""

    def _store_observation(self, ocr_text: str, object_names: list[str]) -> None:
        if self.memory_manager is None:
            return

        parts: list[str] = []
        if ocr_text.strip():
            parts.append(f"text={ocr_text.strip()}")
        if object_names:
            parts.append(f"objects={', '.join(object_names)}")

        if not parts:
            return

        self.memory_manager.store_memory(
            f"Vision observation: {'; '.join(parts)}",
            memory_type=MemoryType.LTM,
            source="vision",
        )

    def _store_detected_object_knowledge(
        self,
        detected_objects: list[DetectedObject],
    ) -> None:
        if self.knowledge_manager is None or not detected_objects:
            return

        if self.knowledge_manager.get_entity(DETECTED_OBJECT_ENTITY) is None:
            self.knowledge_manager.create_entity(DETECTED_OBJECT_ENTITY)

        if not any(
            relationship.name == IS_A_RELATION
            for relationship in self.knowledge_manager.list_relationships()
        ):
            self.knowledge_manager.create_relationship(
                IS_A_RELATION,
                description="Direct category relationship",
            )

        for detected in detected_objects:
            if self.knowledge_manager.get_entity(detected.name) is None:
                self.knowledge_manager.create_entity(detected.name)
            self.knowledge_manager.store_fact(
                detected.name,
                IS_A_RELATION,
                DETECTED_OBJECT_ENTITY,
                confidence=detected.confidence,
                source="vision",
            )

    def _fail_session(
        self,
        session: VisionSession,
        started_at: float,
        exc: Exception,
    ) -> None:
        processing_time = perf_counter() - started_at
        session.fail(str(exc), processing_time)
        self._publish(
            VISION_ERROR,
            {
                "session_id": session.session_id,
                "error": str(exc),
            },
        )

    def _session_for_turn(self, session_id: str | None) -> VisionSession:
        if session_id is None:
            return self.start_session()

        session = self._sessions.get(session_id)
        if session is None:
            return self.start_session(session_id=session_id)

        if session.status != VISION_SESSION_ACTIVE:
            raise ValueError(f"Vision session '{session_id}' is not active.")

        return session

    @property
    def provider(self) -> str:
        """Return the active provider chain."""

        return (
            f"{self.ocr_engine.provider_name}+"
            f"{self.object_detector.provider_name}+"
            f"{self.screen_capture.provider_name}"
        )

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_vision_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)

    @staticmethod
    def _vision_summary(
        ocr_text: str,
        detected_objects: list[DetectedObject],
    ) -> str:
        parts: list[str] = []
        if ocr_text.strip():
            parts.append(f"text: {ocr_text.strip()}")
        if detected_objects:
            names = ", ".join(detected.name for detected in detected_objects)
            parts.append(f"objects: {names}")

        return "Vision context includes " + "; ".join(parts) + "." if parts else ""
