# Scene Assembly Engine

The Scene Assembly Engine is the module in the Video Automation Platform responsible for merging individual scene video clips (MP4) and narration audio tracks (WAV) into finalized scene videos (`scene_NNN_final.mp4`).

---

## Architecture

The assembly sequence executes directly on completion of narration audio generation:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> NarrGen[NarrationGenerationEngine]
    NarrGen --> AudioPkg[AudioPackage]
    AudioPkg --> AssemblyEngine[SceneAssemblyEngine]
    
    subgraph Multiplexing Cycle
        AssemblyEngine --> Probe[ffprobe narration audio duration]
        Probe --> DurationCheck[Compare video duration with audio duration]
        DurationCheck --> |Video is shorter| Loop[FFmpeg loop source image to match audio duration]
        DurationCheck --> |Video is longer| Trim[FFmpeg merge & copy codec with shortest trim]
    end

    Loop --> Writer[SceneAssemblyWriter]
    Trim --> Writer
    Writer --> Write[Save MP4 scene + JSON metadata to 08_scenes/]
    Write --> Validator[SceneAssemblyValidator]
    Validator --> |Valid| Return[Return ScenePackage]
```

---

## Output Layout

The generated finalized MP4 scene videos and their JSON metadata cards are written to the `08_scenes/` output directory:

```
output/
└── 08_scenes/
    ├── scene_001_final.mp4   <- Finalized scene visual and audio track clip
    ├── scene_001.json        <- Associated execution metadata card
    ├── scene_002_final.mp4
    ├── scene_002.json
    └── ...
```

---

## FFmpeg Multiplexing Integration

The engine uses system-level `FFmpeg` to combine media streams efficiently:

1. **Copy Codec Stream Multiplexing**: If the source video duration matches or exceeds the audio narration duration, the assembler uses the copy codec filter to avoid re-encoding overhead and preserve 100% video stream quality:
   ```bash
   ffmpeg -y -i input_video.mp4 -i input_audio.wav -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 -shortest output.mp4
   ```
2. **Looped Visual Sequence Synthesis**: If the video is shorter than the audio, the assembler uses the loop visual sequence filter targeting the source image (obtained via metadata references) to generate a correctly sized looped video segment matched to the audio:
   ```bash
   ffmpeg -y -loop 1 -i source_image.png -i input_audio.wav -c:v libx264 -c:a aac -t {audio_duration} -pix_fmt yuv420p -vf scale={width}:{height} -r {fps} output.mp4
   ```

---

## Model Schema

The data structures are declared in `src/models.py`:

### `SceneAsset`
Represents an individual physical finalized scene clip:
- `file_path` (`str`): Relative or absolute path to the assembled MP4 file.
- `duration` (`float`): Total duration in seconds.
- `resolution` (`str`): Dimensions width x height (e.g. `1920x1080`).
- `fps` (`int`): Video frame rate.

### `SceneMetadata`
Tracks execution parameters and logging logs:
- `video_path` (`str`): Path to input source video clip.
- `audio_path` (`str`): Path to input narration WAV audio file.
- `output_path` (`str`): Path to the saved final MP4 clip.
- `duration` (`float`): Final clip duration in seconds.
- `resolution` (`str`): Assembled video dimensions.
- `fps` (`int`): Assembled video clip frame rate.
- `codec` (`str`): Video and audio codecs used (e.g. `h264/aac`).
- `assembly_time` (`float`): Elapsed execution duration in seconds.
- `timestamp` (`str`): Creation ISO timestamp.

### `ScenePackage`
Consolidated compilation package:
- `scenes` (`List[SceneAsset]`): List of finalized scene assets.
- `metadata` (`List[SceneMetadata]`): Associated metadata cards.

---

## Technical Validation Gates

To ensure the finalized scenes are valid and playable, the `SceneAssemblyValidator` runs the following validation checks:
1. **File Existence Check**: Confirms both the MP4 file and its JSON metadata card exist on disk.
2. **Audio Track Stream Presence**: Uses `ffprobe` to verify that an active audio stream (`codec_type=audio`) is multiplexed into the container.
3. **Format & Specs Probe**: Verifies dimensions (width x height) and positive duration.
4. **Metadata Check**: Verifies that the JSON file contains all required schema keys.
