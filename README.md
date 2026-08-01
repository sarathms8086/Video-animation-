# AI Children's Story Video Automation Platform

An automated pipeline designed to load story subtitles, clean transcripts, generate story structures, extract characters, build scenes with visual prompts, and generate rich storytelling videos for children.

---

## Architecture Overview

This project is built using **modular clean architecture** principles, separating components strictly by their individual domain responsibilities.

```mermaid
graph TD
    A[Subtitle SRT Input] --> B[TranscriptLoader]
    B --> C[main.py Orchestrator]
    C --> D[StoryAnalyzer]
    C --> E[CharacterExtractor]
    C --> F[SceneGenerator]
    C --> G[PromptGenerator]
    C --> H[MarkdownWriter]
    D -.-> I[AIProvider]
    E -.-> I
    F -.-> I
    G -.-> I
```

For a detailed walkthrough of the architectural design, see [docs/ARCHITECTURE.md](file:///D:/Video%20Automation/docs/ARCHITECTURE.md), [docs/SCENE_ASSEMBLY.md](file:///D:/Video%20Automation/docs/SCENE_ASSEMBLY.md), [docs/NARRATION_GENERATION.md](file:///D:/Video%20Automation/docs/NARRATION_GENERATION.md), [docs/VIDEO_GENERATION.md](file:///D:/Video%20Automation/docs/VIDEO_GENERATION.md), [docs/IMAGE_GENERATION.md](file:///D:/Video%20Automation/docs/IMAGE_GENERATION.md), [docs/PROMPT_OPTIMIZATION.md](file:///D:/Video%20Automation/docs/PROMPT_OPTIMIZATION.md), [docs/PROMPT_PACKAGE.md](file:///D:/Video%20Automation/docs/PROMPT_PACKAGE.md), [docs/RETRY_ENGINE.md](file:///D:/Video%20Automation/docs/RETRY_ENGINE.md), [docs/DATA_MODELS.md](file:///D:/Video%20Automation/docs/DATA_MODELS.md), [docs/AI_PIPELINE.md](file:///D:/Video%20Automation/docs/AI_PIPELINE.md), [docs/CHARACTER_BIBLE.md](file:///D:/Video%20Automation/docs/CHARACTER_BIBLE.md), [docs/STORY_PLANNER.md](file:///D:/Video%20Automation/docs/STORY_PLANNER.md), [docs/SCENE_GENERATION.md](file:///D:/Video%20Automation/docs/SCENE_GENERATION.md), [docs/VISUAL_BIBLE.md](file:///D:/Video%20Automation/docs/VISUAL_BIBLE.md), [docs/PIPELINE.md](file:///D:/Video%20Automation/docs/PIPELINE.md), [docs/PRODUCTION_PACKAGE.md](file:///D:/Video%20Automation/docs/PRODUCTION_PACKAGE.md), [docs/PIPELINE_INTEGRATION.md](file:///D:/Video%20Automation/docs/PIPELINE_INTEGRATION.md), [docs/CONFIGURATION.md](file:///D:/Video%20Automation/docs/CONFIGURATION.md), [docs/GEMINI_PROVIDER.md](file:///D:/Video%20Automation/docs/GEMINI_PROVIDER.md), [docs/MODEL_REGISTRY.md](file:///D:/Video%20Automation/docs/MODEL_REGISTRY.md), [docs/MODEL_RESOLUTION.md](file:///D:/Video%20Automation/docs/MODEL_RESOLUTION.md), and [docs/MODEL_SELECTION.md](file:///D:/Video%20Automation/docs/MODEL_SELECTION.md).

---

## Folder Structure

The structural layout of the project workspace is mapped out below:

* **`config/`**: Contains global and environment JSON settings.
* **`data/`**: Subfolders containing input, intermediate, and output assets (videos, subtitles, transcripts, characters, markdown summaries).
* **`docs/`**: Technical architecture guides, guidelines, roadmap, and tasks.
* **`prompts/`**: Houses optimized systemic LLM prompting templates.
* **`src/`**: Source files carrying orchestrators and isolated modules.
* **`tests/`**: Automated unit and integration testing suite.

Refer to [docs/FOLDER_STRUCTURE.md](file:///D:/Video%20Automation/docs/FOLDER_STRUCTURE.md) for direct definitions of directory mappings.

---

## Future Modules & Roadmap

Our pipeline plans to expand across multiple phases:
1. **Foundation & Architecture Setup** (Complete)
2. **AI Provider Integrations & Story Analysis** (Complete - concrete bindings for OpenAI, Claude, Gemini and `StoryAnalyzer` validation setup)
3. **Structured Context Extraction** (Character analysis, prompt generation)
4. **Image & Subtitle Overlay Rendering** (Video generation engine)

For comprehensive milestone targets, refer to [docs/ROADMAP.md](file:///D:/Video%20Automation/docs/ROADMAP.md).

---

## Coding Standards

Developers should consult [docs/CODING_STANDARDS.md](file:///D:/Video%20Automation/docs/CODING_STANDARDS.md) before pushing logic. Key metrics:
* strict typing constraints.
* exclusive usage of `pathlib` for file IO.
* Pydantic schemas for data validations.

---

## Getting Started

### Prerequisites
* Python 3.10+
* FFmpeg (installed and configured in system PATH)

### Installation
1. Setup a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. Setup configurations in [config/settings.json](file:///D:/Video%20Automation/config/settings.json):
   Provide API keys for providers if executing downstream runs.

### How to Run
To test that imports and core configurations load successfully, run the orchestrator entry point:
```bash
python src/main.py
```
