# Platform Development Roadmap

This roadmap tracks implementation milestones for the AI Children's Story Video Automation Platform.

---

## Milestone Stages

### 📅 Phase 1: Project Foundation & Architecture (Current)
- [x] Initial folder structure layout setup.
- [x] Establish abstract `AIProvider` base module definitions.
- [x] Create Pydantic data schemas representing domain entities (`Story`, `Character`, `Scene`, `Project`).
- [x] Implement deterministic parser class `TranscriptLoader` for SRT subtitles cleaning.
- [x] Validate zero compile-time import conflicts.

### 📅 Phase 2: AI Provider Integrations & Story Analysis (TASK-002)
- [x] Implement concrete provider subclasses:
  - `OpenAIProvider` using standard SDK bindings.
  - `AnthropicProvider` using standard SDK bindings.
  - `GeminiProvider` using standard SDK bindings.
- [x] Connect system environment config reading within the Pydantic schema validation pipeline.
- [x] Setup unit and integration testing environments under `tests/`.
- [x] Create `StoryAnalyzer` implementation to parse cleaned transcripts and output validated Story data.

### 📅 Phase 3: Core Domain Model (TASK-003)
- [x] Design central Project orchestration state class.
- [x] Create Pydantic models (Metadata, Character, Appearance, Scene, Prompt, Asset, Narration, Output).
- [x] Implement nested validation and serialization unit tests.

### 📅 Phase 4: AI Pipeline Engine (TASK-004)
- [x] Create isolated loader, renderer, parser, and validator engine sub-packages.
- [x] Implement linear/exponential retry logic with backoff.
- [x] Add dynamic model parameters (timeout, temperature) loading from JSON.
- [x] Establish mock completion unit tests.

### 📅 Phase 5: Character Bible Generator (TASK-005)
- [x] Create CharacterBibleGenerator class with AIEngine logic wrapper.
- [x] Define v1 prompts instructing model arrays exports matching CharacterList.
- [x] Expand Character and Appearance nested model visual variables.
- [x] Implement test_character_generator checking success runs and exception validations.

### 📅 Phase 6: Story Planning Engine (TASK-006)
- [x] Create StoryPlanner class taking generic AIEngine dependency.
- [x] Create story_planning/v1 prompt templates instructing model maps.
- [x] Expand models.py adding SceneOutline and StoryPlan structures.
- [x] Implement test_story_planner checking success and pacing configurations.

### 📅 Phase 7: Scene Generation Engine (TASK-007)
- [x] Refactor SceneGenerator class taking generic AIEngine dependency.
- [x] Define scene_generation/v1 prompt templates instructing model maps.
- [x] Expand models.py adding SceneList array structure.
- [x] Implement test_scene_generator checking success and validation exceptions.

### 📅 Phase 8: Visual Continuity Engine (TASK-008)
- [x] Create VisualContinuityEngine class taking generic AIEngine dependency.
- [x] Define visual_continuity/v1 prompt templates instructing model maps.
- [x] Expand models.py adding VisualBible layout components.
- [x] Implement test_visual_continuity checking success and validation exceptions.

### 📅 Phase 9: Pipeline Orchestrator (TASK-009)
- [x] Create PipelineOrchestrator coordinating stage runs.
- [x] Add pipeline lifecycle event telemetry emitters.
- [x] Add dynamic stage resume check.
- [x] Implement test_pipeline_orchestrator verifying successful runs.

### 📅 Phase 10: Production Package Generator (TASK-010)
- [x] Create ProductionPackageBuilder consolidating stage outputs.
- [x] Add package validation gates.
- [x] Expand models.py adding ProductionPackage layout components.
- [x] Implement test_production_package verifying successful builds.

### 📅 Phase 11: End-to-End Pipeline Integration (TASK-011)
- [x] Integrate Pipeline stages sequentially in PipelineOrchestrator.
- [x] Implement YouTube downloader and CLI interface in src/main.py.
- [x] Generate structured logs and JSON reports.
- [x] Implement test_pipeline_integration verifying integration checks.

### 📅 Phase 12: Configuration and API Key Management (TASK-012)
- [x] Integrate python-dotenv to securely load credentials.
- [x] Refactor config.py with startup validation gates.
- [x] Improve providers immediate validation checks.
- [x] Implement test_configuration verifying key loading and error gates.

### 📅 Phase 13: Native Gemini Provider Migration (TASK-013)
- [x] Replace OpenAI compatibility code with native google-genai Client SDK calls.
- [x] Setup GenerateContentConfig passing Pydantic models directly to response_schema.
- [x] Catch client SDK errors and map them to descriptive custom exception classes.
- [x] Implement test_gemini_provider verifying generations and exception mapping.

### 📅 Phase 14: Dynamic Gemini Model Discovery (TASK-014)
- [x] Query available models from the Client.models.list() dynamically.
- [x] Integrate startup checks inside main.py validating provider availability.
- [x] Implement test_model_registry verifying valid/invalid checks and fallback behaviors.

### 📅 Phase 15: Unified Model Resolution (TASK-015)
- [x] Route provider factory selection through resolved model parameter value.
- [x] Refactor provider constructors to require injected models and remove defaults.
- [x] Implement test_model_resolution verifying factory mapping and orchestrator settings.

### 📅 Phase 16: Smart Gemini Model Selection (TASK-016)
- [x] Implement GeminiModelSelector evaluating capabilities and preference rankings.
- [x] Exclude preview, retired, robotics, computer-use, and specialized models dynamically.
- [x] Implement test_model_selector verifying auto/explicit rules and capability filters.

### 📅 Phase 17: Resilient AI Execution Engine (TASK-017)
- [x] Implement transparent `ResilientAIProvider` proxy wrapper.
- [x] Build transient failure retry logic with exponential backoff and jitter.
- [x] Build intelligent registry-driven model failover.
- [x] Collect total retries, switches, latency, and average retry delay metrics inside pipeline reports.
- [x] Format standardized logging outputs for all execution attempts.

### 📅 Phase 18: Prompt Package Generator (TASK-018)
- [x] Extend `src/models.py` with `PromptType`, `PromptFile`, and `PromptPackage`.
- [x] Implement structured prompt markdown templates in `templates.py`.
- [x] Implement validation for uniqueness and required files in `validator.py`.
- [x] Implement markdown file serialization in `writer.py`.
- [x] Wire `PromptPackageGenerator` orchestration into pipeline completion in `src/main.py`.

### 📅 Phase 19: Prompt Optimization Engine (TASK-019)
- [x] Extend `src/models.py` with `ImageSettings`, `OptimizedPrompt`, and `OptimizedPromptPackage`.
- [x] Create system prompt `prompts/prompt_optimization/v1.md` for LLM enhancement.
- [x] Implement dynamic LLM optimization with robust rule-based programmatic fallback.
- [x] Implement validation for character preservation and Visual Bible references in `validator.py`.
- [x] Implement serialization for optimized prompts, negative prompt reference, and image settings JSON metadata.
- [x] Wire `PromptOptimizationEngine` into pipeline completion in `src/main.py`.

### 📅 Phase 20: Image Generation Engine (TASK-020)
- [x] Extend `src/models.py` with `ImageAsset`, `ImageMetadata`, and `ImagePackage`.
- [x] Create abstract `ImageProvider` and concrete `GeminiImageProvider` with high-quality PIL local fallback synthesis.
- [x] Implement validator checks checking PNG dimensions, formats, and JSON metadata schemas.
- [x] Implement writer saving raw PNG bytes and json metadata descriptors.
- [x] Wire `ImageGenerationEngine` into main orchestrator completion sequence inside `src/main.py`.

### 📅 Phase 21: Scene Video Generation Engine (TASK-021)
- [x] Extend `src/models.py` with `VideoAsset`, `VideoMetadata`, and `VideoPackage`.
- [x] Expand `config/settings.json` and `src/config.py` with video generation specifications.
- [x] Create abstract `VideoProvider` and concrete `GeminiVideoProvider` with H.264 FFmpeg subprocess loop fallback.
- [x] Implement validator checks checking MP4 duration, resolution size, and JSON metadata schemas.
- [x] Wire `VideoGenerationEngine` into main orchestrator completion sequence inside `src/main.py`.

### 📅 Phase 22: Narration Generation Engine (TASK-022)
- [x] Extend `src/models.py` with `AudioAsset`, `AudioMetadata`, and `AudioPackage`.
- [x] Create abstract `NarrationProvider` and concrete `GeminiTTSProvider` with local PCM wave synthesizer fallback.
- [x] Implement validator checks checking WAV sample rate, mono channels, playable frames, and JSON metadata schemas.
- [x] Wire `NarrationGenerationEngine` into main orchestrator completion sequence inside `src/main.py`.

### 📅 Phase 23: Scene Assembly Engine (TASK-023)
- [x] Extend `src/models.py` with `SceneAsset`, `SceneMetadata`, and `ScenePackage`.
- [x] Implement duration synchronization using FFmpeg loop demuxer and stream multiplexing copy.
- [x] Implement validator checking stream presence, duration parameters, and JSON metadata cards.
- [x] Wire `SceneAssemblyEngine` into main orchestrator completion sequence inside `src/main.py`.

### 📅 Phase 24: Final Movie Builder (TASK-024)
- [x] Extend `src/models.py` with `MovieAsset`, `MovieMetadata`, and `MoviePackage`.
- [x] Implement scene discovery, numerical sequence ordering, and FFmpeg copy codec concat list merging.
- [x] Implement validator checking audio presence, expected total duration tolerance, and JSON metadata schemas.
- [x] Wire `MovieBuilder` into main orchestrator completion sequence inside `src/main.py`.
