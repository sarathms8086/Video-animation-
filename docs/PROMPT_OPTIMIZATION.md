# Prompt Optimization Engine

The Prompt Optimization Engine is the module in the Video Automation Platform responsible for transforming basic, template-based prompts into highly descriptive, visually rich, and cinematic prompt files optimized for modern AI image generators (such as Midjourney, DALL-E 3, and Stable Diffusion XL).

---

## Architecture

The optimization sequence runs directly after the base Prompt Package generation completes:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> BaseGen[PromptPackageGenerator]
    BaseGen --> BasePkg[PromptPackage]
    BasePkg --> OptEngine[PromptOptimizationEngine]
    
    subgraph Optimization Cycle
        OptEngine --> LLM[Invoke Google Gemini API]
        LLM --> |Success| Set[Generate Optimized Content]
        LLM --> |Quota / Connection Fail| Fallback[Deterministic Visual Enhancer]
        Fallback --> Set
    end

    Set --> Validator[PromptOptimizerValidator]
    Validator --> |Valid| Writer[OptimizedPromptPackageWriter]
    Writer --> Output[Write base + optimized markdown prompts, negative prompt, and image settings]
```

---

## Output Layout

The optimizer writes both the base prompts and their optimized counterparts, along with global parameters, to the `output/prompts/` target directory:

```
output/
└── prompts/
    ├── character.md             <- Base character reference
    ├── character_optimized.md   <- Optimized character reference
    ├── background.md            <- Base backdrops list
    ├── background_optimized.md  <- Optimized backdrops list
    ├── narration.md             <- Base narration script parameters
    ├── narration_optimized.md   <- Optimized speech-engine narration parameter
    ├── thumbnail.md             <- Base YouTube thumbnail prompt
    ├── thumbnail_optimized.md   <- Optimized YouTube thumbnail prompt
    ├── scene_001.md             <- Base scene prompt 1
    ├── scene_001_optimized.md   <- Optimized scene prompt 1
    ├── negative_prompt.md       <- Standalone global negative prompt reference
    └── image_settings.json      <- Aspect ratio, resolution, style, and quality metadata
```

---

## Model Schema

The schema structures are defined in `src/models.py`:

### `ImageSettings`
Stores visual generation settings:
- `aspect_ratio` (`str`): Target layout ratio (default `"16:9"`).
- `resolution` (`str`): Render resolution target (default `"1920x1080"`).
- `style` (`str`): Visual art style compiled from Visual Bible (e.g. `"watercolor style animation"`).
- `quality` (`str`): Rendering quality level (default `"High"`).

### `OptimizedPrompt`
Represents an individual optimized prompt:
- `name` (`str`): Optimized filename (e.g. `scene_001_optimized.md`).
- `prompt_type` (`PromptType`): The classification category.
- `content` (`str`): Optimized markdown contents.
- `original_name` (`str`): Sibling base prompt filename.

### `OptimizedPromptPackage`
Aggregated output package:
- `files` (`List[PromptFile]`): All base prompt files.
- `optimized_files` (`List[OptimizedPrompt]`): All optimized prompt files.
- `negative_prompt` (`str`): Global reusable negative prompt.
- `image_settings` (`ImageSettings`): Global render configuration.

---

## Quality Validation Gates

To ensure the optimized prompts are high-quality and production-ready, the `PromptOptimizerValidator` enforces the following quality checks before writing files:
1. **Preservation Check**: Validates that all character names (e.g. `Pip`, `Oliver`) present in the original prompt are preserved in the optimized text to avoid loss of narrative context.
2. **Style Reference Check**: Confirms that optimized scene and character prompts reference the Visual Bible rendering style keywords (e.g., `Pixar 3D` or `watercolor`).
3. **Negative Prompt Check**: Verifies the negative prompt is defined and non-empty.
4. **Valid Markdown Check**: Confirms that all files follow standard markdown header structure.

If any validation rule is violated, a `PromptOptimizerValidationError` is raised, halting pipeline execution.

---

## Fallback Execution Model

To ensure high availability and prevent crashes on the free tier (where Google Gemini API frequently hits rate-limiting or quota errors), the engine implements a hybrid fallback mechanism:

1. **LLM Path**: Attempts to optimize prompts contextually using Google Gemini (`gemini-3.5-flash`) via `AIEngine`. The system instruction is loaded from `prompts/prompt_optimization/v1.md`.
2. **Deterministic Fallback**: If the API call fails (quota exhausted, connection timeout, server error), the engine catches the exception and falls back to a deterministic regex-based text enhancer. It enriches the prompt by appending the Visual Bible's style, volumetric lighting, composition details, soft focus depth of field, and the negative prompt list programmatically.
