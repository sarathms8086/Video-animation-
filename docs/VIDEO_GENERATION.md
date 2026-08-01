# Video Generation Engine

The Video Generation Engine is the module in the Video Automation Platform responsible for rendering individual scene video clips (MP4) from optimized visual prompts and generated scene images.

---

## Architecture

The rendering sequence executes directly on completion of scene image generation:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> ImgGen[ImageGenerationEngine]
    ImgGen --> ImgPkg[ImagePackage]
    ImgPkg --> VidEngine[VideoGenerationEngine]
    
    subgraph Rendering Cycle
        VidEngine --> VidProvider[VideoProvider Client Interface]
        VidProvider --> Gemini[GeminiVideoProvider]
        Gemini --> |Success| Video[Generate raw bytes via Veo API]
        Gemini --> |Quota Limit / Endpoint unavailable| Fallback[Local FFmpeg Loop Synthesis]
        Fallback --> Video
    end

    Video --> Writer[VideoGenerationWriter]
    Writer --> Write[Save MP4 video + JSON metadata to 06_videos/]
    Write --> Validator[VideoGenerationValidator]
    Validator --> |Valid| Return[Return VideoPackage]
```

---

## Output Layout

The generated MP4 video clips and their JSON metadata cards are written to the `06_videos/` output directory:

```
output/
└── 06_videos/
    ├── scene_001.mp4   <- Rendered scene visual video clip
    ├── scene_001.json  <- Associated execution metadata card
    ├── scene_002.mp4
    ├── scene_002.json
    └── ...
```

---

## Configuration Settings

The parameters are declared in `config/settings.json` under `"video_generation"`:

- `video_provider` (`str`): The visual provider used (default `"gemini"`).
- `video_model` (`str`): Name of the video generator model (default `"veo-2.0-generate"`).
- `default_duration` (`float`): Default length in seconds (default `5.0`).
- `fps` (`int`): Clip frame rate (default `30`).
- `resolution` (`str`): Target resolution dimensions (default `"1920x1080"`).
- `retry_count` (`int`): Transient failure retry attempts (default `3`).

---

## Model Schema

The data structures are declared in `src/models.py`:

### `VideoAsset`
Represents an individual physical MP4 clip asset:
- `file_path` (`str`): Relative or absolute path to the MP4 file.
- `duration` (`float`): Duration in seconds.
- `resolution` (`str`): Dimensions width x height (e.g. `1920x1080`).
- `fps` (`int`): Framerate speed.

### `VideoMetadata`
Tracks execution parameters and logging logs:
- `provider` (`str`): The visual video provider used.
- `model` (`str`): The name of the specific model.
- `source_image` (`str`): Path to the source keyframe image used to generate the video.
- `prompt` (`str`): The exact optimized prompt text sent to the generator.
- `duration` (`float`): Duration in seconds.
- `resolution` (`str`): Video size dimensions.
- `fps` (`int`): Frame rate.
- `generation_time` (`float`): Elapsed execution duration in seconds.
- `timestamp` (`str`): Creation ISO timestamp.
- `output_path` (`str`): Physical saved file path.
- `cost` (`float`): Associated generation billing cost.

### `VideoPackage`
Consolidated compilation package:
- `videos` (`List[VideoAsset]`): List of generated video assets.
- `metadata` (`List[VideoMetadata]`): Associated metadata cards.

---

## Physical Validation Gates

To ensure the visual clips are valid and uncorrupted, the `VideoGenerationValidator` runs the following physical validation checks:
1. **File Existence Check**: Confirms both the MP4 file and its JSON metadata card exist on disk.
2. **Technical Format Probe**: Runs `ffprobe` to verify that the video header conforms to standard MP4 formats.
3. **Specs Alignment**: Validates that actual framerate, resolution size, and duration match expected specifications (e.g. `5.0` seconds at `1920x1080` resolution).
4. **Metadata Check**: Verifies that the JSON file contains all required schema keys.

---

## Fallback Rendering Model

To prevent pipeline crashes due to quota limits or lack of Vertex access on the Google Gemini API, the provider uses a local fallback rendering system:

1. **API Path**: Attempts to generate the video contextually using Gemini Video (`veo-2.0-generate`) models.
2. **Local Fallback**: If the API call fails, the provider catches the exception, prints a warning, and falls back to converting the static scene image into a H.264 MP4 clip using an `FFmpeg` loop command subprocess.
