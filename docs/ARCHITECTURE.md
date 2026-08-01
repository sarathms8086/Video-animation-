# System Architecture

This document describes the architectural layout, modules, and data flow patterns of the AI Children's Story Video Automation Platform.

---

## Architecture Design Principles

The codebase adheres strictly to the following principles:

1. **Separation of Concerns (SoC)**: Each module owns one distinct, logical layer (e.g. configuration extraction, transcript cleaning, file writing).
2. **Abstract Interface Layers**: Core service dependencies like LLM providers are hidden behind abstract interface classes, allowing hot-swapping between services (OpenAI, Anthropic, Google Gemini) without touching downstream execution structures.
3. **Unified Central State Object**: A single root model (`Project`) manages overall workspace execution context parameters (assets, story, characters, narration, output). Every pipeline module consumes and transforms this `Project` object exclusively to avoid dictionary mapping inconsistencies.

---

## System Workflow & Core Modules

The typical execution workflow passes through the following modules:

```
[SRT Subtitle]
      │
      ▼
┌───────────────────────────────────────┐
│           TranscriptLoader            │  <-- Parses and cleans SRT timelines
└───────────────────────────────────────┘
      │
      ▼ [Clean Plaintext]
┌───────────────────────────────────────┐
│            StoryAnalyzer              │  <-- Summarizes core narrative flow via LLM
└───────────────────────────────────────┘
      │
      ▼ [Story schema]
┌───────────────────────────────────────┐
│          CharacterExtractor           │  <-- Extracts character details and visual profiles
└───────────────────────────────────────┘
      │
      ▼ [List[Character] schema]
┌───────────────────────────────────────┐
│             StoryPlanner              │  <-- Formulates structured production outlines
└───────────────────────────────────────┘
      │
      ▼ [StoryPlan schema]
┌───────────────────────────────────────┐
│            SceneGenerator             │  <-- Generates chronological scene boards
└───────────────────────────────────────┘
      │
      ▼ [List[Scene] schema]
┌───────────────────────────────────────┐
│        VisualContinuityEngine         │  <-- Generates consistent Visual Bible profiles
└───────────────────────────────────────┘
      │
      ▼ [VisualBible schema]
┌───────────────────────────────────────┐
│       ProductionPackageBuilder        │  <-- Consolidates outputs into static packages
└───────────────────────────────────────┘
      │
      ▼ [ProductionPackage schema]
┌───────────────────────────────────────┐
│           PromptGenerator             │  <-- Constructs descriptive Midjourney visual prompts
└───────────────────────────────────────┘
      │
      ▼ [Descriptive prompt string]
┌───────────────────────────────────────┐
│           MarkdownWriter              │  <-- Formats story output to markdown reports
└───────────────────────────────────────┘
```

### Module Interfaces

* **[config.py](file:///D:/Video%20Automation/src/config.py)**: Exposes a standardized global settings module (`CONFIG`), populated dynamically using Pydantic validating settings structure. Securely loads API credentials from `.env` files via `python-dotenv` and runs provider-aware validation gates on startup.
* **[ai_provider.py](file:///D:/Video%20Automation/src/ai_provider.py)**: Defines `AIProvider` base class, concrete execution bindings (`OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`), and `ResilientAIProvider` proxy wrapper. Implements factory provider loader (`get_provider`) returning a resilient provider instance wrapping the concrete provider.
* **[ai/](file:///D:/Video%20Automation/src/ai/)**: Generates standardized AI pipeline engines (`AIEngine`), `ExecutionEngine` coordinating model failover lists, `RetryEngine` handling backoffs, jitters, and transient error checking, and thread-safe `MetricsCollector` (`METRICS`) aggregating pipeline execution statistics. Also handles isolated prompt templates loader, substitution renderer, JSON parsing, and schema validations.
* **[character_extractor.py](file:///D:/Video%20Automation/src/character_extractor.py)**: Implements `CharacterBibleGenerator` extracting consistent, reusable, and scene-independent visual character profiles from transcript inputs.
* **[downloader.py](file:///D:/Video%20Automation/src/downloader.py)**: Exposes `YouTubeDownloader` utilizing the `yt-dlp` library to download and extract subtitles/transcripts dynamically from YouTube video URLs.
* **[models.py](file:///D:/Video%20Automation/src/models.py)**: Enforces domain integrity validation schemas (`Character`, `Scene`, `Story`, `Project`) containing nested child properties.
* **[providers/model_registry.py](file:///D:/Video%20Automation/src/providers/model_registry.py)**: Implements `GeminiModelRegistry` handling automatic Gemini model discovery, caching available API models list in memory, and resolving safe fallback logic.
* **[providers/model_selector.py](file:///D:/Video%20Automation/src/providers/model_selector.py)**: Implements `GeminiModelSelector` providing capability filtering filters and preference rankings to dynamically select the best available model.
* **[pipeline/](file:///D:/Video%20Automation/src/pipeline/)**: Houses the `PipelineOrchestrator` package coordinating linear stages, emission events, error tracking metrics, and dynamic execution resumability.
* **[production/](file:///D:/Video%20Automation/src/production/)**: Houses the `ProductionPackageBuilder` package consolidating stage outputs into a single immutable verified package ready for downstream rendering.
* **[scene_generator.py](file:///D:/Video%20Automation/src/scene_generator.py)**: Implements `SceneGenerator` converting story plans, verified character lists, and script details into sequences of detailed Scene objects.
* **[story_analyzer.py](file:///D:/Video%20Automation/src/story_analyzer.py)**: Formulates transcript analysis tasks by requesting structured outputs from configured client models using isolated prompts template formatting.
* **[story_planner.py](file:///D:/Video%20Automation/src/story_planner.py)**: Implements `StoryPlanner` compiling verified characters, metadata, and story info into a structured story production outline.
* **[visual_continuity.py](file:///D:/Video%20Automation/src/visual_continuity.py)**: Implements `VisualContinuityEngine` compiling styles, characters, environments, and negative prompting rules into a structured Visual Bible.
* **[prompt_package/](file:///D:/Video%20Automation/src/prompt_package/)**: Standardizes prompt package generation (`PromptPackageGenerator`), structured templates formatting (`templates.py`), markdown file writing (`writer.py`), and validation controls (`validator.py`).
* **[prompt_optimizer/](file:///D:/Video%20Automation/src/prompt_optimizer/)**: Standardizes prompt optimization logic (`PromptOptimizationEngine`), negative prompt styling compilation, validation controls (`validator.py`), and writing services (`writer.py`).
* **[image_generation/](file:///D:/Video%20Automation/src/image_generation/)**: Implements visual rendering pipeline (`ImageGenerationEngine`), image client interfaces (`ImageProvider`, `GeminiImageProvider`), validator checks (`validator.py`), and writing services (`writer.py`).
* **[video_generation/](file:///D:/Video%20Automation/src/video_generation/)**: Implements scene video rendering pipeline (`VideoGenerationEngine`), video provider interfaces (`VideoProvider`, `GeminiVideoProvider`), validator checks (`validator.py`), and writing services (`writer.py`).
* **[narration/](file:///D:/Video%20Automation/src/narration/)**: Implements voiceover speech synthesis pipeline (`NarrationGenerationEngine`), Speech client interfaces (`NarrationProvider`, `GeminiTTSProvider`), validator checks (`validator.py`), and writing services (`writer.py`).
* **[movie_builder/](file:///D:/Video%20Automation/src/movie_builder/)**: Implements final movie compilation pipeline (`MovieBuilder`), validator checks (`validator.py`), and writing services (`writer.py`).
* **[utils.py](file:///D:/Video%20Automation/src/utils.py)**: Houses decoupled utilities like custom standard file reader/writers.
* **[main.py](file:///D:/Video%20Automation/src/main.py)**: Non-logical central manager running compilation sequences, orchestrating pipelines, compiling base prompt packages, executing prompt optimizations, generating visual images, compiling scene video clips, generating scene narration WAV files, merging scene audio/video tracks, and assembling the finalized movie.

