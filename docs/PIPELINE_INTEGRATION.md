# End-to-End Pipeline Integration

This document details the workflow configuration, CLI options, output logs, and schemas of the End-to-End Pipeline Integration.

---

## 1. Execution Flow & Modes

The pipeline compiles project metadata by running stages sequentially from scripts inputs. There are two supported execution modes:

```
  [Mode 1: Transcript Path] ──► [Transcript Loader] ──┐
                                                      ├──► [Pipeline Stages] ──► [ProductionPackage]
  [Mode 2: YouTube URL]     ──► [YouTube Downloader] ─┘
```

* **Mode 1 (Existing Transcript)**: Loads local text transcripts or subtitle files (.srt/.vtt) directly.
* **Mode 2 (YouTube Downloader)**: Fetches audio and auto-generated English subtitles from YouTube using `yt-dlp` dynamically, converts them to SRT format, cleans formatting duplicates, and runs execution.

---

## 2. CLI Usage Examples

```bash
# Mode 1: Run using an existing local transcript text file
python src/main.py --transcript data/transcripts/story.txt

# Mode 1: Run using a raw local SRT subtitle file
python src/main.py --transcript data/subtitles/story.en.srt

# Mode 2: Download auto-generated subtitles and run pipeline
python src/main.py --url "https://www.youtube.com/watch?v=btwD1eHl9kE"

# Customize the target output directory
python src/main.py --transcript data/transcripts/story.txt --output custom_output/
```

---

## 3. Expected JSON Outputs

The output directory contains three files summarizing the run:

### 📄 `project.json`
Stores the complete state mapping of the `Project` model, including characters extracted, scene lists, and pipeline execution logs.

### 📄 `production_package.json`
An immutable, validated snapshot of the project outputs consolidated under the `ProductionPackage` schema:
```json
{
  "project": { ... },
  "metadata": { ... },
  "render_settings": { ... },
  "asset_requirements": { ... },
  "generation_settings": { ... },
  "export_settings": { ... },
  "quality_targets": { ... }
}
```

### 📄 `pipeline_report.json`
Execution telemetry log report detailing warning counts, errors, completed/failed stages, and duration:
```json
{
  "execution_time": 4.21,
  "completed_stages": [
    "STORY_ANALYZED",
    "CHARACTERS_READY",
    "STORY_PLANNED",
    "SCENES_READY",
    "VISUAL_BIBLE_READY"
  ],
  "failed_stages": [],
  "provider": "gemini",
  "model": "gemini-1.5-flash",
  "warnings": [],
  "errors": []
}
```

---

## 4. Structured Logs

Structured log files tracking detailed tracebacks, timestamps, and stage execution details are continuously saved under:
* **[logs/pipeline.log](file:///D:/Video%20Automation/logs/pipeline.log)**
