# Sigma 2.0 Decisions

## Decision Log

This file records architectural decisions as Sigma 2.0 evolves.

## 0001: Phase-Based Development

Status: Accepted

Sigma 2.0 will be built in strict phases. Each phase must preserve clear scope
and avoid pulling in future-system behavior early.

## 0002: Phase 0 Has No AI Logic

Status: Accepted

Phase 0 exists only to establish repository structure, startup behavior,
configuration, logging, tests, and documentation. AI features begin in later
phases.

## 0003: Local-First Foundation

Status: Accepted

The foundation should assume local ownership of configuration, logs, tests, and
future data. External services are not required for Phase 0.

## 0004: Protocol Events Are Required for Kernel Publishing

Status: Accepted

Beginning in Phase 2, the Kernel publishes Sigma Protocol events instead of the
earlier Phase 1 event dictionaries. The Event Bus remains a simple delivery
mechanism, while event creation and validation belong to the Protocol system.

## 0005: Security Starts with Identity and Permissions Only

Status: Accepted

Phase 2 security includes user identities, roles, and simple permission checks.
It does not include passwords, sessions, encryption, policy engines, or external
authentication providers.

## 0006: Model Manager Tracks Metadata Only

Status: Accepted

The Phase 2 Model Manager registers metadata and simulates loading state. It
does not load, run, download, train, or evaluate AI models.

## 0007: Memory Starts With STM And SQLite LTM

Status: Accepted

Phase 3 introduces Sigma Memory Kit v1 with an in-memory short-term store and a
SQLite-backed long-term store. SQLite keeps the system local-first,
offline-capable, and dependency-free while still giving Sigma persistent memory.

## 0008: Memory Records Use A Stable Minimal Shape

Status: Accepted

Every Phase 3 memory record contains `id`, `content`, `importance`,
`confidence`, `source`, `timestamp`, and `last_accessed`. Additional semantic
structures such as knowledge graph links or reasoning traces are deferred to
later phases.

## 0009: Memory Operations Publish Protocol Events

Status: Accepted

When connected to the Kernel, memory operations publish Sigma Protocol events
such as `MEMORY_STORE`, `MEMORY_RETRIEVE`, `MEMORY_UPDATE`, `MEMORY_DELETE`,
and `MEMORY_ARCHIVE`. This keeps future modules able to subscribe without
coupling directly to memory storage.

## 0010: Memory Scoring Is Rule-Based Only

Status: Accepted

Phase 3 memory scoring uses simple keyword rules. It does not perform language
understanding, reasoning, embeddings, model inference, or knowledge graph
construction.

## 0011: Knowledge Stores Direct Facts Only

Status: Accepted

Phase 4 introduces Sigma Knowledge System v1 for entities, relationships, and
direct facts. It stores `Dog IS_A Animal` and `Animal IS_A LivingThing`, but it
does not infer `Dog IS_A LivingThing`. Reasoning and graph traversal are
reserved for later phases.

## 0012: Knowledge Uses SQLite Persistence

Status: Accepted

Knowledge data is stored locally in SQLite at `data/sigma_knowledge.db` by
default. This keeps the knowledge layer local-first, offline-capable, and free
of external database dependencies.

## 0013: Conflicting Facts Are Tracked, Not Deleted

Status: Accepted

The truth tracker can mark lower-confidence conflicting facts as `conflict`,
while keeping all facts stored. Higher-confidence facts are marked `accepted`.
This preserves source history and avoids hidden destructive behavior.

## 0014: Knowledge Actions Publish Protocol Events

Status: Accepted

Knowledge entity creation, relationship creation, fact storage, fact updates,
and fact deletion publish Sigma Protocol events through the Kernel so future
modules can subscribe without coupling to SQLite storage.

## 0015: Reasoning Is Read-Only Over Knowledge

Status: Accepted

Phase 5 reasoning reads facts from the Knowledge System and returns separate
reasoning results. It does not automatically store inferred facts in the
Knowledge Graph. Future phases may decide whether and how inferred knowledge is
promoted into stored facts.

## 0016: Initial Reasoning Supports Only Transitive IS_A

Status: Accepted

The first Sigma Reasoning System supports only `IS_A` transitive reasoning, such
as `Dog IS_A Animal` and `Animal IS_A LivingThing` producing
`Dog IS_A LivingThing`. Other relationship types, probabilistic reasoning,
planning, and model-based reasoning are deferred.

## 0017: Reasoning Must Stop Safely

Status: Accepted

Reasoning includes cycle detection and fixed safety limits for depth,
inference count, and runtime. Cycles and limit breaches publish protocol events
before raising errors.

## 0018: Reasoning Results Must Be Explainable

Status: Accepted

Every reasoning result records its source facts, conclusion, confidence,
reasoning type, and inference chain. This keeps Phase 5 results inspectable
without requiring language understanding or agent behavior.

## 0019: Language Understanding Is Rule-Based In Phase 6

Status: Accepted

Phase 6 converts simple human text into structured Sigma intents and entities
using explicit rules only. It does not use machine learning, LLMs, embeddings,
or external services.

## 0020: Language Understanding Does Not Execute Actions

Status: Accepted

The Language Manager produces structured `LanguageResult` objects and publishes
language events. It does not directly store memories, store knowledge, run
reasoning, plan tasks, or execute actions. Future planning and action phases
will decide how to consume language results.

## 0021: Initial Intents Are Narrow And Explicit

Status: Accepted

Phase 6 supports only `STORE_MEMORY`, `RETRIEVE_MEMORY`, `STORE_KNOWLEDGE`,
`RETRIEVE_KNOWLEDGE`, `REASON`, and `UNKNOWN`. Unsupported language maps to
`UNKNOWN` instead of guessing.

## 0022: Language Events Use Sigma Protocol

Status: Accepted

Language input, intent detection, entity extraction, and processing completion
publish Sigma Protocol events through the Kernel so future modules can observe
language understanding without coupling to parser internals.

## 0023: Voice Is An Input/Output Plugin

Status: Accepted

Phase 14 voice does not become a second intelligence system. Voice converts
audio to text, sends text through the existing Conversation and Response
pipeline, and converts the final response text into voice output.

## 0024: Voice Is Offline-First

Status: Accepted

The initial Voice System uses dependency-free mock STT and TTS providers so the
core remains fully offline and testable. Local providers such as Vosk, Whisper
Local, Piper, and pyttsx3 can be added behind provider interfaces later.

## 0025: Voice Events Use Sigma Protocol Through The Kernel

Status: Accepted

Voice session, audio, transcription, request, response, speech, end, and error
events are created as Sigma Protocol events and published through
`SigmaKernel.publish_event`.

## 0026: Wake Word Stripping Is Separate From Intelligence

Status: Accepted

The wake-word detector only strips a simple leading activation word such as
`Sigma`. The remaining text is forwarded to the existing Sigma pipeline for
language, memory, reasoning, planning, action, and response behavior.

## 0027: Vision Is A Perception Plugin

Status: Accepted

Phase 15 vision does not become a second intelligence system. Vision extracts
text and object context from images or approved screen captures, then forwards
that context through the existing Conversation and Response pipeline.

## 0028: Vision Is Offline-First

Status: Accepted

The initial Vision System uses dependency-free mock image, OCR, object
detection, and screen capture providers so Sigma remains fully offline and
testable. Local providers such as OpenCV, Tesseract, Pillow, YOLO, and CLIP can
be added behind provider interfaces later.

## 0029: Screen Capture Requires Approval

Status: Accepted

Screen capture is treated as a sensitive perception action. The Phase 15 screen
capture facade requires explicit approval before capturing, and the default
provider is a mock so tests do not access the real desktop.

## 0030: Vision Stores Through Existing Managers Only

Status: Accepted

Vision observations may be stored through `MemoryManager`, and detected object
facts may be stored through `KnowledgeManager`. Vision never writes directly to
memory or knowledge databases.

## 0031: Vision Events Use Sigma Protocol Through The Kernel

Status: Accepted

Vision session, image, screen capture, OCR, object detection, context,
completion, and error events are created as Sigma Protocol events and published
through `SigmaKernel.publish_event`.
