# Sigma 2.0 Architecture

## Purpose

Sigma 2.0 is a personal AI operating system designed to grow through strict,
modular phases. Phase 15 adds an offline-first Vision System as a perception
plugin around the existing intelligence pipeline.

## Completed Scope

- Repository structure
- Startup entry point
- Configuration loading
- Basic file logging
- Testing framework
- Documentation structure
- Kernel event bus and module manager
- Sigma Protocol v1 event envelopes
- Security identity and permission foundation
- Model metadata manager foundation
- Sigma Memory Kit v1
- Sigma Knowledge System v1
- Sigma Reasoning System v1
- Sigma Language Understanding v1
- Sigma Response System v1
- Sigma Conversation Layer v1
- Sigma Planning System v1
- Sigma Action System v1
- Sigma Event Journal v1
- Sigma Memory Consolidation v1
- Sigma Local LLM Helper Layer v1
- Sigma Voice System v1
- Sigma Vision System v1

## Phase 15 Non-Goals

- No cloud speech requirement
- No separate voice intelligence
- No separate vision intelligence
- No direct memory, knowledge, planning, or action bypass
- No direct provider dependency on Vosk, Whisper, Piper, or pyttsx3 yet
- No direct provider dependency on OpenCV, Tesseract, Pillow, YOLO, or CLIP yet
- No agent execution
- No learning system

## Module Boundaries

- `kernel`: central event communication and module registration
- `protocol`: Sigma Protocol v1 event creation and validation
- `memory`: Sigma Memory Kit v1 for STM, LTM, validation, scoring, and events
- `knowledge`: Sigma Knowledge System v1 for entities, relationships, direct facts, and truth tracking
- `reasoning`: Sigma Reasoning System v1 for read-only transitive `IS_A` inference
- `language`: Sigma Language Understanding v1 for rule-based parsing into intents and entities
- `planning`: Sigma Planning System v1
- `actions`: Sigma Action System v1
- `voice`: Sigma Voice System v1 for STT, wake-word handling, conversation forwarding, and TTS
- `vision`: Sigma Vision System v1 for image loading, screen capture, OCR, object detection, and context forwarding
- `agents`: future agent system
- `learning`: future learning system
- `security`: user identity and permission foundation
- `monitoring`: future health and observability tools
- `models`: metadata-only model manager foundation
- `data`: local runtime data storage
- `logs`: local log output
- `tests`: automated tests

## Memory Architecture

Sigma Memory Kit v1 is the first intelligence-related subsystem. It can store,
retrieve, update, delete, validate, score, and archive memory records, but it
does not reason over memories.

### Memory Record

Every memory uses this structure:

```json
{
  "id": "",
  "content": "",
  "importance": 0,
  "confidence": 1.0,
  "source": "",
  "timestamp": "",
  "last_accessed": ""
}
```

### Short-Term Memory

`memory/stm.py` stores recent memories in RAM with a configurable capacity.
When the store is full, the oldest memory is removed first.

### Long-Term Memory

`memory/ltm.py` stores persistent memories in SQLite at
`data/sigma_memory.db` by default. It uses only Python's standard `sqlite3`
library.

### Memory Manager

`memory/memory_manager.py` coordinates STM, LTM, validation, scoring, and event
publishing. It is the central interface for memory operations.

### Validation And Scoring

`memory/memory_validator.py` rejects invalid records, including empty content,
invalid IDs, importance outside `0..10`, and confidence outside `0.0..1.0`.

`memory/memory_scorer.py` assigns an initial importance score using simple
keyword rules for terms such as `name`, `goal`, `project`, and `important`.

### Memory Events

Memory operations publish Sigma Protocol events when a `SigmaKernel` is
attached:

- `MEMORY_STORE`
- `MEMORY_RETRIEVE`
- `MEMORY_UPDATE`
- `MEMORY_DELETE`
- `MEMORY_ARCHIVE`

## Knowledge Architecture

Sigma Knowledge System v1 stores facts and relationships. It supports direct
knowledge such as `Dog IS_A Animal` and `Animal IS_A LivingThing`, but it does
not infer `Dog IS_A LivingThing`.

### Entity

`knowledge/entity.py` defines graph nodes with:

- `id`
- `name`
- `type`
- `created_at`

Examples include `Dog`, `Animal`, `Fruit`, and `Food`.

### Relationship

`knowledge/relationship.py` defines relationship types with:

- `id`
- `name`
- `description`

Examples include `IS_A`, `PART_OF`, `RELATED_TO`, and `HAS_PROPERTY`.

### Fact

`knowledge/fact.py` stores direct statements:

```json
{
  "entity": "Dog",
  "relation": "IS_A",
  "target": "Animal",
  "confidence": 0.95,
  "source": "user",
  "timestamp": "..."
}
```

The implementation also stores `id` and `validation_status` so facts can be
updated, deleted, and tracked without removing conflicts.

### Truth Tracker

`knowledge/truth_tracker.py` marks direct conflicts without deleting them.
For example, `Dog IS_A Animal` and `Dog IS_A Vehicle` can both exist. The
higher-confidence fact is marked `accepted`, and the lower-confidence fact is
marked `conflict`.

### Knowledge Graph

`knowledge/knowledge_graph.py` persists entities, relationships, and facts in
SQLite at `data/sigma_knowledge.db` by default. It supports direct retrieval
only and does not traverse the graph.

### Knowledge Manager

`knowledge/knowledge_manager.py` is the central interface for creating
entities, creating relationships, storing facts, retrieving facts, updating
facts, deleting facts, truth tracking, and publishing knowledge events.

### Knowledge Events

Knowledge actions publish Sigma Protocol events through the Kernel:

- `KNOWLEDGE_ENTITY_CREATED`
- `KNOWLEDGE_RELATIONSHIP_CREATED`
- `KNOWLEDGE_FACT_STORED`
- `KNOWLEDGE_FACT_UPDATED`
- `KNOWLEDGE_FACT_DELETED`

## Reasoning Architecture

Sigma Reasoning System v1 reads existing knowledge facts and produces separate
reasoning results. It does not automatically store inferred facts in the
Knowledge Graph.

### Inference Rule

`reasoning/inference_rule.py` currently supports only transitive `IS_A`
reasoning:

```text
A IS_A B
B IS_A C

A IS_A C
```

No other relationship types are inferred in Phase 5.

### Reasoning Result

`reasoning/reasoning_result.py` represents inferred knowledge:

```json
{
  "source_fact_1": "Dog IS_A Animal",
  "source_fact_2": "Animal IS_A LivingThing",
  "conclusion": "Dog IS_A LivingThing",
  "confidence": 0.9,
  "reasoning_type": "TRANSITIVE"
}
```

The implementation also marks results as `inferred` and includes an
`inference_chain` for explanation.

### Cycle Detection

`reasoning/cycle_detector.py` prevents loops such as:

```text
A IS_A B
B IS_A C
C IS_A A
```

Cycles raise a meaningful error and stop reasoning.

### Reasoning Limits

`reasoning/reasoning_limits.py` protects the system with:

- `MAX_DEPTH = 10`
- `MAX_INFERENCES = 100`
- `MAX_REASONING_TIME_SECONDS = 5.0`

Reasoning stops safely when limits are reached.

### Inference Engine

`reasoning/inference_engine.py` retrieves direct facts from the Knowledge
Manager, applies the supported inference rule, and returns reasoning results.
It does not write to SQLite or modify stored facts.

### Reasoning Manager

`reasoning/reasoning_manager.py` is the central interface for running
reasoning, validating reasoning results, listing generated inferences, and
publishing reasoning events.

### Reasoning Events

Reasoning actions publish Sigma Protocol events through the Kernel:

- `REASONING_STARTED`
- `REASONING_COMPLETED`
- `REASONING_INFERENCE_CREATED`
- `REASONING_LIMIT_REACHED`
- `REASONING_CYCLE_DETECTED`

## Language Architecture

Sigma Language Understanding v1 converts simple English inputs into structured
Sigma language results. It is rule-based only and does not use AI models,
machine learning, or LLMs.

### Tokenizer

`language/tokenizer.py` normalizes text, removes extra spaces, lowercases
tokens, and splits input into simple tokens.

Example:

```text
My name is Gurupavan

my, name, is, gurupavan
```

### Intent Detection

`language/intent.py` supports these initial intents:

- `STORE_MEMORY`
- `RETRIEVE_MEMORY`
- `STORE_KNOWLEDGE`
- `RETRIEVE_KNOWLEDGE`
- `REASON`
- `UNKNOWN`

Intent detection uses explicit rules such as `my name is ...`,
`what is my name`, and direct `X is a Y` statements.

### Entity Extraction

`language/entity.py` extracts important values from supported patterns.

Examples:

```text
My name is Gurupavan

Gurupavan
```

```text
Dog is an Animal

Dog
Animal
```

### Language Result

`language/language_result.py` returns structured parser output:

```json
{
  "intent": "STORE_MEMORY",
  "entities": ["Gurupavan"],
  "confidence": 1.0,
  "source_text": "My name is Gurupavan"
}
```

### Parser

`language/parser.py` combines tokenization, intent detection, entity extraction,
and confidence assignment into one result.

### Language Manager

`language/language_manager.py` is the central interface for processing user
text, storing processed language results for the current manager lifetime, and
publishing language events.

### Language Events

Language processing publishes Sigma Protocol events through the Kernel:

- `LANGUAGE_INPUT_RECEIVED`
- `LANGUAGE_INTENT_DETECTED`
- `LANGUAGE_ENTITY_EXTRACTED`
- `LANGUAGE_PROCESSING_COMPLETED`

## Voice Architecture

Sigma Voice System v1 is a plugin-style input/output layer. It does not parse
intent, store memory, retrieve knowledge, reason, plan, or execute actions on
its own. Voice converts audio to text, sends that text through the existing
conversation and response pipeline, then converts Sigma's response text into a
voice output.

### Voice Flow

```text
Voice Input
Speech To Text
Conversation Layer
Language
Memory / Knowledge / Reasoning / Planning / Actions
Response
Text To Speech
Voice Output
```

`voice/voice_manager.py` is the entry point. It owns voice sessions, receives
audio, calls the configured STT facade, applies simple wake-word stripping,
forwards the resulting request to `ConversationManager`, sends the response to
the configured TTS facade, and returns a `VoiceResult`.

### Offline-First Voice Design

Phase 14 ships with dependency-free mock providers so the system works fully
offline in tests. Provider interfaces live in `voice/provider_base.py`; future
local providers such as Vosk, Whisper Local, Piper, and pyttsx3 can be added
behind the same `transcribe(audio)` and `speak(text)` boundaries.

### Voice Sessions And Results

`VoiceSession` stores the active session id, timestamp, latest audio id,
latest transcribed request text, latest response text, duration, and status.
`VoiceResult` stores the transcription sent into Sigma, response text, active
provider pair, confidence, processing time, audio output id, and success flag.

### Voice Events

Voice activity publishes Sigma Protocol events through the Kernel:

- `VOICE_SESSION_STARTED`
- `VOICE_AUDIO_RECEIVED`
- `VOICE_TRANSCRIBED`
- `VOICE_REQUEST_SENT`
- `VOICE_RESPONSE_RECEIVED`
- `VOICE_SPOKEN`
- `VOICE_SESSION_ENDED`
- `VOICE_ERROR`

Voice never publishes directly to the event bus and never bypasses normal
response, memory, knowledge, planning, action, or security paths.

## Vision Architecture

Sigma Vision System v1 is a perception layer. It does not become a second
intelligence system. Vision loads images or approved screen captures, extracts
text and object context, updates conversation context, and forwards user
prompts or OCR text through the existing Sigma pipeline.

### Vision Flow

```text
Camera / Screen / Image
Vision Layer
Conversation Layer
Language
Memory / Knowledge / Reasoning / Planning / Actions
Response
User
```

`vision/vision_manager.py` is the entry point. It coordinates image loading,
screen capture, OCR, object detection, optional memory observation storage,
optional detected-object knowledge storage, and response generation through
`ConversationManager`.

### OCR Pipeline

`vision/image_loader.py` loads PNG, JPG, JPEG, and BMP inputs into a
dependency-free `StandardImage`. `vision/ocr_engine.py` exposes
`extract_text(image)` behind an OCR provider interface. Phase 15 ships with a
mock OCR provider; Tesseract or other local OCR engines can be added behind the
same interface later.

### Object Detection Pipeline

`vision/object_detector.py` exposes `detect(image)` and returns detected object
records with names, confidence, and metadata. Phase 15 ships with a mock object
provider; YOLO, CLIP, or other local detectors can be added behind the provider
interface later.

### Screen Understanding

`vision/screen_capture.py` requires approval before capturing the screen. The
initial provider returns a mock screen image so tests remain offline and do not
touch the real desktop. Approved captures still flow through OCR, object
detection, conversation context, and response handling.

### Vision Memory And Knowledge

Vision may store observations only through `MemoryManager`, using source
`vision`. Vision may store detected object facts only through `KnowledgeManager`,
such as `Laptop IS_A DetectedObject`. It never writes directly to databases.

### Vision Sessions And Results

`VisionSession` stores the session id, timestamp, image source, OCR result,
detected object names, processing time, and status. `VisionResult` stores text,
objects, confidence, provider chain, processing time, response text, success,
and supporting data.

### Vision Events

Vision activity publishes Sigma Protocol events through the Kernel:

- `VISION_SESSION_STARTED`
- `VISION_IMAGE_RECEIVED`
- `VISION_SCREEN_CAPTURED`
- `VISION_TEXT_EXTRACTED`
- `VISION_OBJECTS_DETECTED`
- `VISION_CONTEXT_CREATED`
- `VISION_SESSION_COMPLETED`
- `VISION_ERROR`

## Design Principles

- Local-first
- Offline-capable
- Private by default
- Modular and replaceable components
- Clear boundaries between systems
- Simple foundations before advanced intelligence
