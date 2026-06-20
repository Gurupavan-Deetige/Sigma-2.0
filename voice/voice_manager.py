"""Voice manager for Sigma Voice System Phase 14."""

from __future__ import annotations

from time import perf_counter
from typing import Any
from uuid import uuid4

from conversation import ConversationManager, SESSION_ENDED
from kernel.kernel import SigmaKernel
from protocol import ProtocolEvent
from response import ResponseManager
from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech
from voice.voice_events import (
    VOICE_AUDIO_RECEIVED,
    VOICE_ERROR,
    VOICE_REQUEST_SENT,
    VOICE_RESPONSE_RECEIVED,
    VOICE_SESSION_ENDED,
    VOICE_SESSION_STARTED,
    VOICE_SPOKEN,
    VOICE_TRANSCRIBED,
    create_voice_event,
)
from voice.voice_result import VoiceResult
from voice.voice_session import (
    VOICE_SESSION_ACTIVE,
    VoiceSession,
)
from voice.wake_word import WakeWord


class VoiceManager:
    """Coordinate voice input/output through Sigma's existing pipeline."""

    def __init__(
        self,
        speech_to_text: SpeechToText | None = None,
        text_to_speech: TextToSpeech | None = None,
        wake_word: WakeWord | None = None,
        conversation_manager: ConversationManager | None = None,
        response_manager: ResponseManager | None = None,
        kernel: SigmaKernel | None = None,
    ) -> None:
        self.kernel = (
            kernel
            or getattr(conversation_manager, "kernel", None)
            or getattr(response_manager, "kernel", None)
            or SigmaKernel()
        )
        self.speech_to_text = speech_to_text or SpeechToText()
        self.text_to_speech = text_to_speech or TextToSpeech()
        self.wake_word = wake_word or WakeWord()
        self.conversation_manager = conversation_manager or ConversationManager(
            response_manager=response_manager,
            kernel=self.kernel,
        )
        self._sessions: dict[str, VoiceSession] = {}

    def start_session(
        self,
        session_id: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> VoiceSession:
        """Start a voice session and its matching conversation session."""

        session = VoiceSession.create(session_id=session_id)
        if session.session_id in self._sessions:
            raise ValueError(f"Voice session '{session.session_id}' already exists.")

        self.conversation_manager.start_session(
            session_id=session.session_id,
            context=context,
        )
        self._sessions[session.session_id] = session
        self._publish(VOICE_SESSION_STARTED, session.to_dict())
        return session

    def stop_session(self, session_id: str) -> VoiceSession:
        """Stop a voice session and end its conversation session."""

        session = self._require_session(session_id)
        conversation_session = self.conversation_manager.get_session(session_id)
        if conversation_session is not None and conversation_session.state != SESSION_ENDED:
            self.conversation_manager.end_session(session_id)

        session.end()
        self._publish(VOICE_SESSION_ENDED, session.to_dict())
        return session

    def get_session(self, session_id: str) -> VoiceSession | None:
        """Return a voice session by ID."""

        return self._sessions.get(session_id)

    def receive_audio(
        self,
        audio: Any,
        session_id: str | None = None,
        audio_id: str | None = None,
    ) -> VoiceResult:
        """Receive audio, send text through Sigma, and speak the response."""

        session = self._session_for_turn(session_id)
        input_audio_id = audio_id or str(uuid4())
        started_at = perf_counter()
        session.record_audio(input_audio_id)
        self._publish(
            VOICE_AUDIO_RECEIVED,
            {
                "session_id": session.session_id,
                "input_audio_id": input_audio_id,
            },
        )

        try:
            raw_transcription = self.speech_to_text.transcribe(audio)
            wake_result = self.wake_word.detect(raw_transcription)
            request_text = wake_result.remaining_text.strip()
            if not request_text:
                raise ValueError("Voice request text must not be empty.")

            session.record_transcription(request_text)
            self._publish(
                VOICE_TRANSCRIBED,
                {
                    "session_id": session.session_id,
                    "input_audio_id": input_audio_id,
                    "transcription": request_text,
                    "raw_transcription": raw_transcription,
                    "wake_word_detected": wake_result.detected,
                    "confidence": self.speech_to_text.confidence,
                },
            )
            self._publish(
                VOICE_REQUEST_SENT,
                {
                    "session_id": session.session_id,
                    "text": request_text,
                },
            )

            conversation_result = self.conversation_manager.process_user_message(
                session.session_id,
                request_text,
            )
            response_text = conversation_result.response_text
            self._publish(
                VOICE_RESPONSE_RECEIVED,
                {
                    "session_id": session.session_id,
                    "response_text": response_text,
                    "success": conversation_result.success,
                },
            )

            audio_output = self.text_to_speech.speak(response_text)
            processing_time = perf_counter() - started_at
            session.record_response(response_text, processing_time)
            self._publish(
                VOICE_SPOKEN,
                {
                    "session_id": session.session_id,
                    "response_text": response_text,
                    "audio_output": audio_output,
                },
            )

            return VoiceResult(
                transcription=request_text,
                response=response_text,
                provider=self.provider,
                confidence=self.speech_to_text.confidence,
                processing_time=processing_time,
                audio_output=audio_output,
                success=conversation_result.success,
            )
        except Exception as exc:
            processing_time = perf_counter() - started_at
            session.fail(str(exc), processing_time)
            self._publish(
                VOICE_ERROR,
                {
                    "session_id": session.session_id,
                    "input_audio_id": input_audio_id,
                    "error": str(exc),
                },
            )
            raise

    def process_text(
        self,
        text: str,
        session_id: str | None = None,
    ) -> VoiceResult:
        """Process already-transcribed local text through the voice path."""

        return self.receive_audio({"text": text}, session_id=session_id)

    @property
    def provider(self) -> str:
        """Return the active STT/TTS provider pair."""

        return f"{self.speech_to_text.provider_name}+{self.text_to_speech.provider_name}"

    def _session_for_turn(self, session_id: str | None) -> VoiceSession:
        if session_id is None:
            return self.start_session()

        session = self._sessions.get(session_id)
        if session is None:
            return self.start_session(session_id=session_id)

        if session.status != VOICE_SESSION_ACTIVE:
            raise ValueError(f"Voice session '{session_id}' is not active.")

        return session

    def _require_session(self, session_id: str) -> VoiceSession:
        session = self._sessions.get(session_id)
        if session is None:
            raise KeyError(f"Voice session '{session_id}' is not stored.")

        return session

    def _publish(self, event_name: str, payload: dict[str, Any]) -> ProtocolEvent:
        event = create_voice_event(event_name=event_name, payload=payload)
        return self.kernel.publish_event(event)
