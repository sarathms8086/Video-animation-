# Prompt Package Generator

The Prompt Package Generator is the module in the Video Automation Platform responsible for compiling, formatting, validating, and saving production-ready text prompts from the consolidated pipeline results.

These prompts are deterministic and structurally bound to the **Visual Bible** and the **Character Bible**, ensuring consistent aesthetics, clothing, lighting, camera layouts, and narrator directions without introducing conflicting hallucinated descriptions.

---

## Architecture

The generation sequence integrates directly on pipeline completion:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> Build[ProductionPackageBuilder]
    Build --> Package[ProductionPackage]
    Package --> PromptGen[PromptPackageGenerator]
    
    subgraph Generator Methods
        PromptGen --> |1| Char[generate_character_prompt]
        PromptGen --> |2| Scene[generate_scene_prompt]
        PromptGen --> |3| Back[generate_background_prompt]
        PromptGen --> |4| Narr[generate_narration_prompt]
        PromptGen --> |5| Thumb[generate_thumbnail_prompt]
    end

    Char & Scene & Back & Narr & Thumb --> Gather[Compile PromptFiles]
    Gather --> Validator[PromptPackageValidator]
    Validator --> |Valid| Writer[PromptPackageWriter]
    Writer --> Output[Write markdown files to output/prompts/]
```

---

## Output Layout

The generator automatically serializes the files into the `output/prompts/` target directory:

```
output/
└── prompts/
    ├── character.md    <- Consistent multi-character styling reference
    ├── background.md   <- Reusable environments/backdrop descriptions
    ├── narration.md    <- Vocal directions (tone, pacing, audience)
    ├── thumbnail.md    <- High-clickability Pixar-style thumbnail prompt
    ├── scene_001.md    <- Keyframe image generation prompt for Scene 1
    ├── scene_002.md    <- Keyframe image generation prompt for Scene 2
    └── ...
```

---

## Model Schema

The data structures are declared in `src/models.py`:

### `PromptType` (str Enum)
Defines the category classification of the prompt:
- `character`
- `background`
- `narration`
- `thumbnail`
- `scene`

### `PromptFile`
Represents an individual prompt file:
- `name` (`str`): File name (e.g. `scene_001.md`).
- `prompt_type` (`PromptType`): Classification category.
- `content` (`str`): Generated markdown contents.

### `PromptPackage`
Represents the collective output package:
- `files` (`List[PromptFile]`): List of compiled files.

---

## Validation Gates

Before writing the files to disk, the `PromptPackageValidator` enforces the following quality checks:
1. **Content Check**: Ensures no generated file has blank or empty content.
2. **Uniqueness Check**: Validates that every scene prompt has unique visual prompts (preventing redundant keyframe generations).
3. **Required Files**: Confirms that `character.md`, `narration.md`, and `thumbnail.md` are present.
4. **Scene Check**: Verifies that at least one scene keyframe prompt was generated.

If any check fails, a `PromptPackageValidationError` is raised, halting pipeline execution before garbage data is serialized.

---

## Templates Reference

Prompts are generated dynamically using strict format layout engines defined in `src/prompt_package/templates.py`. Here are the core specifications:

### Scene Prompt Example
```markdown
# Scene 001: Pip enters the woods

Use this prompt to generate the keyframe image for this scene.

## Midjourney / Image Generator Prompt
**Prompt**: watercolor illustration of Pip (male Squirrel in red hoodie) walking slowly into the pine woods. eye-level medium shot, morning sun rays lighting, cheerful mood. --ar 16:9

- **Environment Setting**: Woods (A bright sunny pine forest.)
- **Involved Characters**: Pip (male Squirrel in red hoodie)
- **Actions Description**: Once upon a time, Pip walked into the deep woods.
- **Lighting**: morning sun rays
- **Mood**: cheerful
- **Camera Angle/Setup**: eye-level medium shot
- **Rendering Style**: watercolor illustration
- **Negative Prompt**: blurry, distorted hands, text, watermark
```

### Thumbnail Prompt Example
```markdown
# YouTube Video Thumbnail Prompt

Use this prompt to generate a highly clickable, bright, and emotional YouTube thumbnail.

- **Visual Subject**: An eye-catching, high-contrast emotional closeup scene depicting key characters showing surprise and joy.
- **Characters**: Pip (a friendly Squirrel)
- **Setting/Background backdrop**: in Woods (A bright sunny pine forest.)
- **Composition modifiers**: Eye-catching focal point, close-up/medium shot of main characters, optimized for mobile screens.
- **Style modifiers**: Bright colors, highly emotional facial expressions, Pixar-quality 3D animation style, cinematic lighting, soft focus background, highly detailed.
- **Negative Prompt**: Text, words, letters, signatures, watermark, logo, low quality, dark mood.
```

---

## Configuration & Usage

The generator automatically uses settings parameters from the pipeline. To run the end-to-end flow and produce the prompt directory, execute the main package script:

```bash
python src/main.py --url <youtube_url> --output <output_directory>
```
