"""Tests for Sigma Vision System Phase 15."""

from __future__ import annotations

import pytest

from conversation import ConversationHistory, ConversationManager
from kernel import SigmaKernel
from knowledge import KnowledgeGraph, KnowledgeManager
from language import LanguageManager
from memory import LongTermMemory, MemoryManager, MemoryType, ShortTermMemory
from protocol import PROTOCOL_VERSION, validate_event
from reasoning import ReasoningManager
from response import RESPONSE_GENERATED, ResponseManager
from vision import (
    VISION_CONTEXT_CREATED,
    VISION_EVENTS,
    VISION_IMAGE_RECEIVED,
    VISION_OBJECTS_DETECTED,
    VISION_SCREEN_CAPTURED,
    VISION_SESSION_COMPLETED,
    VISION_SESSION_STARTED,
    VISION_TEXT_EXTRACTED,
    ImageLoader,
    MockOCRProvider,
    MockObjectDetectionProvider,
    MockScreenCaptureProvider,
    OCREngine,
    ObjectDetector,
    ScreenCapture,
    StandardImage,
    VisionManager,
    VisionSession,
    create_vision_event,
)

PNG_BYTES = b"\x89PNG\r\n\x1a\nmock-image"
JPG_BYTES = b"\xff\xd8\xffmock-image"


def create_vision_manager(
    tmp_path,
) -> tuple[VisionManager, MemoryManager, KnowledgeManager, SigmaKernel]:
    kernel = SigmaKernel()
    memory_manager = MemoryManager(
        stm=ShortTermMemory(),
        ltm=LongTermMemory(tmp_path / "sigma_memory.db"),
        kernel=kernel,
    )
    knowledge_manager = KnowledgeManager(
        graph=KnowledgeGraph(tmp_path / "sigma_knowledge.db"),
        kernel=kernel,
    )
    response_manager = ResponseManager(
        language_manager=LanguageManager(kernel=kernel),
        memory_manager=memory_manager,
        knowledge_manager=knowledge_manager,
        reasoning_manager=ReasoningManager(knowledge_manager, kernel=kernel),
        kernel=kernel,
    )
    conversation_manager = ConversationManager(
        history=ConversationHistory(tmp_path / "sigma_conversation.db"),
        response_manager=response_manager,
        kernel=kernel,
    )
    manager = VisionManager(
        conversation_manager=conversation_manager,
        response_manager=response_manager,
        screen_capture=ScreenCapture(
            MockScreenCaptureProvider(
                text="VS Code open with Sigma 2.0",
                objects=["VS Code", "Editor"],
            )
        ),
        kernel=kernel,
    )
    return manager, memory_manager, knowledge_manager, kernel


def test_image_loader_loads_supported_file_and_bytes(tmp_path) -> None:
    image_path = tmp_path / "sample.png"
    image_path.write_bytes(PNG_BYTES)
    loader = ImageLoader()

    file_image = loader.load(image_path)
    memory_image = loader.load(JPG_BYTES)

    assert file_image.image_format == "PNG"
    assert file_image.source == str(image_path)
    assert memory_image.image_format == "JPG"
    assert memory_image.source == "memory"


def test_image_loader_rejects_unsupported_image(tmp_path) -> None:
    image_path = tmp_path / "sample.gif"
    image_path.write_bytes(b"GIF89a")

    with pytest.raises(ValueError, match="Unsupported image format"):
        ImageLoader().load(image_path)


def test_ocr_engine_mock_extracts_metadata_text() -> None:
    image = StandardImage(
        source="upload.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"text": "Sigma 2.0 Architecture"},
    )

    result = OCREngine(MockOCRProvider(default_text="fallback")).extract_text(image)

    assert result == "Sigma 2.0 Architecture"


def test_object_detector_mock_extracts_metadata_objects() -> None:
    image = StandardImage(
        source="desk.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"objects": ["Laptop", {"name": "Monitor", "confidence": 0.7}]},
    )

    objects = ObjectDetector(MockObjectDetectionProvider()).detect(image)

    assert [detected.name for detected in objects] == ["Laptop", "Monitor"]
    assert objects[1].confidence == 0.7


def test_screen_capture_requires_approval() -> None:
    capture = ScreenCapture(MockScreenCaptureProvider(text="screen text"))

    with pytest.raises(PermissionError, match="requires approval"):
        capture.capture()

    image = capture.capture(approved=True)
    assert image.source == "screen"
    assert image.metadata["text"] == "screen text"


def test_vision_session_tracks_results_and_status() -> None:
    session = VisionSession.create(session_id="vision-session")

    session.record_image("upload.png")
    session.record_ocr("My name is Gurupavan")
    session.record_objects(["Laptop"])
    session.complete(0.01)

    assert session.to_dict()["session_id"] == "vision-session"
    assert session.to_dict()["objects_detected"] == ["Laptop"]
    assert session.status == "completed"


def test_vision_event_helper_is_protocol_compliant() -> None:
    event = create_vision_event(
        VISION_SESSION_STARTED,
        payload={"session_id": "session-1"},
    )

    assert validate_event(event) is True
    assert event["version"] == PROTOCOL_VERSION
    assert set(VISION_EVENTS) == {
        VISION_SESSION_STARTED,
        VISION_IMAGE_RECEIVED,
        VISION_SCREEN_CAPTURED,
        VISION_TEXT_EXTRACTED,
        VISION_OBJECTS_DETECTED,
        VISION_CONTEXT_CREATED,
        VISION_SESSION_COMPLETED,
        "VISION_ERROR",
    }


def test_vision_event_helper_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown vision event"):
        create_vision_event("VISION_UNKNOWN", payload={})


def test_vision_manager_forwards_ocr_text_to_response_pipeline(tmp_path) -> None:
    manager, memory_manager, _, _ = create_vision_manager(tmp_path)
    image = StandardImage(
        source="name.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"text": "My name is Gurupavan"},
    )

    result = manager.process_image(image, session_id="vision-name")

    memories = memory_manager.list_memories(MemoryType.LTM)
    assert result.text == "My name is Gurupavan"
    assert result.response == "I have stored your name as Gurupavan."
    assert memories[0].content == "My name is Gurupavan"


def test_vision_manager_answers_image_text_prompt_from_context(tmp_path) -> None:
    manager, _, _, _ = create_vision_manager(tmp_path)
    image = StandardImage(
        source="text.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"text": "My name is Gurupavan"},
    )

    result = manager.process_image(
        image,
        session_id="vision-text",
        user_prompt="What text is in this image?",
    )

    assert result.response == "The image contains the text: My name is Gurupavan."


def test_vision_manager_can_store_observation_memory(tmp_path) -> None:
    manager, memory_manager, _, _ = create_vision_manager(tmp_path)
    image = StandardImage(
        source="remember.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"text": "Remember this screenshot", "objects": ["VS Code"]},
    )

    manager.process_image(
        image,
        session_id="vision-memory",
        user_prompt="What text is in this image?",
        remember=True,
    )

    memories = memory_manager.list_memories(MemoryType.LTM)
    assert memories[0].source == "vision"
    assert memories[0].content == (
        "Vision observation: text=Remember this screenshot; objects=VS Code"
    )


def test_vision_manager_stores_detected_objects_as_knowledge(tmp_path) -> None:
    manager, _, knowledge_manager, _ = create_vision_manager(tmp_path)
    image = StandardImage(
        source="objects.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"objects": ["Laptop"]},
    )

    manager.process_image(
        image,
        session_id="vision-knowledge",
        store_knowledge=True,
    )

    facts = knowledge_manager.get_facts(
        entity="Laptop",
        relation="IS_A",
        target="DetectedObject",
    )
    assert len(facts) == 1
    assert facts[0].source == "vision"


def test_vision_manager_publishes_kernel_events_and_uses_response_pipeline(
    tmp_path,
) -> None:
    manager, _, _, kernel = create_vision_manager(tmp_path)
    received_events: list[dict] = []

    for event_name in (
        VISION_SESSION_STARTED,
        VISION_IMAGE_RECEIVED,
        VISION_TEXT_EXTRACTED,
        VISION_OBJECTS_DETECTED,
        VISION_CONTEXT_CREATED,
        RESPONSE_GENERATED,
        VISION_SESSION_COMPLETED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    image = StandardImage(
        source="events.png",
        image_format="PNG",
        data=PNG_BYTES,
        metadata={"text": "My name is Gurupavan"},
    )
    result = manager.process_image(image, session_id="vision-events")

    assert result.response == "I have stored your name as Gurupavan."
    assert [event["event"] for event in received_events] == [
        VISION_SESSION_STARTED,
        VISION_IMAGE_RECEIVED,
        VISION_TEXT_EXTRACTED,
        VISION_OBJECTS_DETECTED,
        VISION_CONTEXT_CREATED,
        RESPONSE_GENERATED,
        VISION_SESSION_COMPLETED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)


def test_vision_manager_processes_approved_screen_capture(tmp_path) -> None:
    manager, _, _, kernel = create_vision_manager(tmp_path)
    captured_events: list[str] = []
    kernel.event_bus.register_listener(
        VISION_SCREEN_CAPTURED,
        lambda event: captured_events.append(event["event"]),
    )

    result = manager.process_screen(session_id="screen-demo", approved=True)

    assert result.text == "VS Code open with Sigma 2.0"
    assert result.objects == ["VS Code", "Editor"]
    assert result.response == (
        "I can see VS Code and Editor, and the visible text is: "
        "VS Code open with Sigma 2.0."
    )
    assert captured_events == [VISION_SCREEN_CAPTURED]
