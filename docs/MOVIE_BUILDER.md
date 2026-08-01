# Final Movie Builder Engine

The Final Movie Builder is the final stage of the Video Automation Platform MVP pipeline. It discovers, sorts, and merges all finalized scene videos (`scene_NNN_final.mp4`) into a single consolidated, finalized movie output (`final_movie.mp4`).

---

## Architecture

The movie builder runs on completion of scene assembly stages:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> Assembly[SceneAssemblyEngine]
    Assembly --> ScenesPkg[ScenePackage]
    ScenesPkg --> Builder[MovieBuilder]
    
    subgraph Merging Loop
        Builder --> Discover[Scan scene finalized MP4 clips in 08_scenes/]
        Discover --> Sort[Sort scene files numerically by sequence number]
        Sort --> ConcatList[Write absolute paths to concat_list.txt]
        ConcatList --> FFmpegConcat[FFmpeg concat demuxer copy stream]
    end

    FFmpegConcat --> Write[Save final_movie.mp4 + movie_metadata.json + pipeline_report.json to 09_final/]
    Write --> Validator[MovieBuilderValidator]
    Validator --> |Valid| Return[Return MoviePackage]
```

---

## Output Layout

The finalized outputs are saved inside the `09_final/` output directory:

```
output/
└── 09_final/
    ├── final_movie.mp4       <- Consolidated assembled movie
    ├── movie_metadata.json   <- Executed compile metadata card
    └── pipeline_report.json  <- Duplicated overall pipeline stats card
```

---

## FFmpeg Concat Demuxer Merging

To merge the files without re-encoding, preserving 100% of the original video and audio quality, the builder writes paths to a temporary `concat_list.txt` configuration and triggers the FFmpeg copy codec concat demuxer:

```bash
ffmpeg -y -f concat -safe 0 -i concat_list.txt -c copy final_movie.mp4
```

---

## Model Schema

The data structures are declared in `src/models.py`:

### `MovieAsset`
Represents the compiled final movie:
- `file_path` (`str`): Relative or absolute path to the compiled MP4 final movie file.
- `duration` (`float`): Total duration in seconds.
- `resolution` (`str`): Video resolution dimensions.
- `fps` (`int`): Video frame rate.

### `MovieMetadata`
Tracks compile parameters and metrics:
- `project_id` (`str`): Target project ID reference.
- `number_of_scenes` (`int`): Count of scenes merged.
- `total_duration` (`float`): Total duration in seconds.
- `resolution` (`str`): Assembled video dimensions.
- `fps` (`int`): Frame rate.
- `codec` (`str`): Codecs used during compilation (e.g. `h264/aac`).
- `output_path` (`str`): Saved movie location.
- `assembly_time` (`float`): Merging processing time in seconds.
- `timestamp` (`str`): Creation ISO timestamp.

### `MoviePackage`
Consolidated compilation package:
- `movie` (`MovieAsset`): Compiled final movie asset.
- `metadata` (`MovieMetadata`): Associated metadata records.

---

## Technical Validation Gates

To ensure movie compilation correctness, the `MovieBuilderValidator` runs the following technical quality checks:
1. **File Existence Check**: Confirms both the movie file and its JSON metadata card exist on disk.
2. **Audio Track Stream Presence**: Uses `ffprobe` to verify that an active audio stream is multiplexed into the final MP4 container.
3. **Pacing and Scene Inclusion Check**: Compares the final movie duration against the sum duration of all discovered scene files. If the duration difference exceeds 0.5s tolerance, validation fails to guarantee no scenes are missing.
4. **Metadata Check**: Verifies that the JSON file contains all required schema keys.
