# Narration Generation Engine

The Narration Generation Engine is the module in the Video Automation Platform responsible for generating Text-to-Speech (TTS) audio narration files (WAV) for every scene from the generated scene script.

---

## Architecture

The speech rendering sequence executes directly on completion of scene video rendering:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> VidGen[VideoGenerationEngine]
    VidGen --> VidPkg[VideoPackage]
    VidPkg --> NarrEngine[NarrationGenerationEngine]
    
    subgraph Audio Generation Cycle
        NarrEngine --> NarrProvider[NarrationProvider Client Interface]
        NarrProvider --> Gemini[GeminiTTSProvider]
        Gemini --> |Success| Audio[Generate raw bytes via Speech API]
        Gemini --> |Local Fallback| Fallback[Local Wave PCM Synthesis]
        Fallback --> Audio
    end

    Audio --> Writer[NarrationGenerationWriter]
    Writer --> Write[Save WAV audio + JSON metadata to 07_audio/]
    Write --> Validator[NarrationGenerationValidator]
    Validator --> |Valid| Return[Return AudioPackage]
```

---

## Output Layout

The generated voiceover WAV files and their corresponding JSON metadata descriptors are stored in the `07_audio/` output directory:

```
output/
└── 07_audio/
    ├── scene_001.wav   <- Rendered narration audio voiceover clip
    ├── scene_001.json  <- Associated execution metadata card
    ├── scene_002.wav
    ├── scene_002.json
    └── ...
```

---

## Default Audio Settings

The default values used by the engine include:
- **Language**: `English`
- **Voice**: `Female Friendly`
- **Style**: `Warm`
- **Target**: `Children`
- **Speed**: `1.0`
- **Sample Rate**: `24000 Hz`
- **Format**: `wav` (16-bit Mono PCM)

---

## Model Schema

The data structures are declared in `src/models.py`:

### `AudioAsset`
Represents an individual physical WAV file asset:
- `file_path` (`str`): Relative or absolute path to the WAV audio file.
- `duration` (`float`): Duration in seconds.
- `sample_rate` (`int`): Audio sample rate in Hz (default `24000`).

### `AudioMetadata`
Tracks execution parameters and logging logs:
- `provider` (`str`): The name of the Speech provider used (e.g. `GeminiTTSProvider`).
- `model` (`str`): The name of the specific model.
- `voice` (`str`): The voice type description.
- `language` (`str`): The language used.
- `duration` (`float`): Duration in seconds.
- `sample_rate` (`int`): Audio sample rate in Hz.
- `generation_time` (`float`): Elapsed execution duration in seconds.
- `timestamp` (`str`): Creation ISO timestamp.
- `output_path` (`str`): Physical saved file path.

### `AudioPackage`
Consolidated compilation package:
- `audio_assets` (`List[AudioAsset]`): List of generated audio assets.
- `metadata` (`List[AudioMetadata]`): Associated metadata cards.

---

## Physical Validation Gates

To ensure the audio clips are valid and uncorrupted, the `NarrationGenerationValidator` runs the following physical validation checks:
1. **File Existence Check**: Confirms both the WAV file and its JSON metadata card exist on disk.
2. **Technical Format Probe**: Opens the WAV file using python's built-in `wave` module to verify the PCM headers, Mono channel layout, and correct sample rate (e.g. `24000` Hz).
3. **Playability Check**: Validates that actual frame size is positive (duration > 0.0 seconds).
4. **Metadata Check**: Verifies that the JSON file contains all required schema keys.

---

## Fallback Synthesis Model

To prevent pipeline crashes due to rate limits or quota errors, the concrete provider implements a local fallback:
1. **API Path**: Attempts to generate the voiceover contextually using the Gemini TTS API.
2. **Local Fallback**: If the API call fails or is not configured, the provider catches the exception, calculates the estimated speaking duration based on narration text word counts (assuming a friendly pacing of 2.5 words per second), and programmatically writes a clean, uncorrupted PCM WAV file containing a warm pleasant sine wave tone.
