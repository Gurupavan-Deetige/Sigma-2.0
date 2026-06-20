"""Tests for Sigma Voice System Phase 14."""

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
from voice import (
    VOICE_AUDIO_RECEIVED,
    VOICE_EVENTS,
    VOICE_REQUEST_SENT,
    VOICE_RESPONSE_RECEIVED,
    VOICE_SESSION_ENDED,
    VOICE_SESSION_STARTED,
    VOICE_SPOKEN,
    VOICE_TRANSCRIBED,
    MockSpeechToTextProvider,
    MockTextToSpeechProvider,
    SpeechToText,
    TextToSpeech,
    VoiceManager,
    VoiceSession,
    WakeWord,
    create_voice_event,
)


def create_voice_manager(
    tmp_path,
) -> tuple[VoiceManager, MemoryManager, SigmaKernel, MockTextToSpeechProvider]:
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
    tts_provider = MockTextToSpeechProvider()
    manager = VoiceManager(
        conversation_manager=conversation_manager,
        text_to_speech=TextToSpeech(tts_provider),
        kernel=kernel,
    )
    return manager, memory_manager, kernel, tts_provider


def test_voice_manager_stores_and_retrieves_memory_by_voice(tmp_path) -> None:
    manager, memory_manager, _, tts_provider = create_voice_manager(tmp_path)

    stored = manager.receive_audio("My name is Gurupavan", session_id="voice-demo")
    retrieved = manager.receive_audio("What is my name?", session_id="voice-demo")

    memories = memory_manager.list_memories(MemoryType.LTM)
    assert stored.response == "I have stored your name as Gurupavan."
    assert retrieved.response == "Your name is Gurupavan."
    assert memories[0].content == "My name is Gurupavan"
    assert tts_provider.spoken_texts == [
        "I have stored your name as Gurupavan.",
        "Your name is Gurupavan.",
    ]
    assert stored.audio_output.startswith("mock-audio://")


def test_voice_manager_uses_wake_word_remaining_text(tmp_path) -> None:
    manager, _, _, _ = create_voice_manager(tmp_path)

    result = manager.receive_audio(
        "Sigma: My name is Gurupavan",
        session_id="wake-demo",
    )

    assert result.transcription == "My name is Gurupavan"
    assert result.response == "I have stored your name as Gurupavan."


def test_speech_to_text_mock_accepts_text_bytes_and_mappings() -> None:
    provider = MockSpeechToTextProvider(
        transcriptions={"audio-1": "mapped text"},
        confidence=0.8,
    )
    stt = SpeechToText(provider)

    assert stt.transcribe("hello") == "hello"
    assert stt.transcribe(b"hello bytes") == "hello bytes"
    assert stt.transcribe({"audio": "audio-1"}) == "mapped text"
    assert stt.provider_name == "mock-stt"
    assert stt.confidence == 0.8


def test_text_to_speech_mock_records_spoken_text() -> None:
    provider = MockTextToSpeechProvider()
    tts = TextToSpeech(provider)

    audio_output = tts.speak("Hello voice")

    assert audio_output.startswith("mock-audio://")
    assert provider.spoken_texts == ["Hello voice"]
    assert tts.provider_name == "mock-tts"


def test_wake_word_detects_prefix_and_preserves_non_wake_text() -> None:
    detector = WakeWord("Sigma")

    detected = detector.detect("Sigma open VS Code")
    missing = detector.detect("open VS Code")

    assert detected.detected is True
    assert detected.remaining_text == "open VS Code"
    assert missing.detected is False
    assert missing.remaining_text == "open VS Code"


def test_voice_session_tracks_latest_turn_and_status() -> None:
    session = VoiceSession.create(session_id="session-1")

    session.record_audio("audio-1")
    session.record_transcription("My name is Gurupavan")
    session.record_response("I have stored your name as Gurupavan.", 0.01)
    session.end()

    assert session.to_dict()["session_id"] == "session-1"
    assert session.to_dict()["input_audio_id"] == "audio-1"
    assert session.status == "ended"


def test_voice_event_helper_is_protocol_compliant() -> None:
    event = create_voice_event(
        VOICE_SESSION_STARTED,
        payload={"session_id": "session-1"},
    )

    assert validate_event(event) is True
    assert event["version"] == PROTOCOL_VERSION
    assert set(VOICE_EVENTS) == {
        VOICE_SESSION_STARTED,
        VOICE_AUDIO_RECEIVED,
        VOICE_TRANSCRIBED,
        VOICE_REQUEST_SENT,
        VOICE_RESPONSE_RECEIVED,
        VOICE_SPOKEN,
        VOICE_SESSION_ENDED,
        "VOICE_ERROR",
    }


def test_voice_event_helper_rejects_unknown_event() -> None:
    with pytest.raises(ValueError, match="Unknown voice event"):
        create_voice_event("VOICE_UNKNOWN", payload={})


def test_voice_manager_publishes_kernel_events_and_uses_response_pipeline(
    tmp_path,
) -> None:
    manager, _, kernel, _ = create_voice_manager(tmp_path)
    received_events: list[dict] = []

    for event_name in (
        VOICE_SESSION_STARTED,
        VOICE_AUDIO_RECEIVED,
        VOICE_TRANSCRIBED,
        VOICE_REQUEST_SENT,
        RESPONSE_GENERATED,
        VOICE_RESPONSE_RECEIVED,
        VOICE_SPOKEN,
        VOICE_SESSION_ENDED,
    ):
        kernel.event_bus.register_listener(event_name, received_events.append)

    result = manager.receive_audio("My name is Gurupavan", session_id="event-demo")
    manager.stop_session("event-demo")

    assert result.response == "I have stored your name as Gurupavan."
    assert [event["event"] for event in received_events] == [
        VOICE_SESSION_STARTED,
        VOICE_AUDIO_RECEIVED,
        VOICE_TRANSCRIBED,
        VOICE_REQUEST_SENT,
        RESPONSE_GENERATED,
        VOICE_RESPONSE_RECEIVED,
        VOICE_SPOKEN,
        VOICE_SESSION_ENDED,
    ]
    assert all(event["version"] == PROTOCOL_VERSION for event in received_events)
