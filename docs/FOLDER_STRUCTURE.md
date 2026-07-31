# Folder Structure

This file defines the directory tree organization of the AI Children's Story Video Automation Platform.

---

## Directory Layout

```
Video Automation/
├── config/                  # Configuration profiles
│   └── settings.json        # Global project settings (API keys, path anchors)
├── data/                    # Workspace file storage
│   ├── videos/              # Saved raw input source videos
│   ├── subtitles/           # Raw downloaded SRT files
│   ├── transcripts/         # Extracted cleaned transcript paragraph outputs
│   ├── markdown/            # Story analysis markdown documents
│   ├── characters/          # Extracted character sheets
│   └── output/              # Finished compiled videos output
├── docs/                    # Architectural documents and standards guides
│   ├── tasks/               # Actionable development stage tasks
│   ├── ARCHITECTURE.md      # Module orchestration documentation
│   ├── CODING_STANDARDS.md  # Python formatting guidelines
│   ├── FOLDER_STRUCTURE.md  # Workspace structure mapping
│   └── ROADMAP.md           # Project target timelines
├── prompts/                 # Context templates for model parsing pipelines
├── src/                     # Core Python modules
│   ├── ai_provider.py       # Abstract AI integration bindings
│   ├── character_extractor.py# Extract visual character shapes
│   ├── config.py            # Settings loader module using pathlib
│   ├── main.py              # System entry orchestrator
│   ├── markdown_writer.py   # Markdown output writer module
│   ├── models.py            # Domain validating Pydantic models
│   ├── prompt_generator.py  # Midjourney/DALL-E image prompt builder
│   ├── scene_generator.py   # Script scenes segmentation module
│   ├── story_analyzer.py    # Clean transcript summarizing module
│   ├── transcript_loader.py # Subtitle loader and text deduplicator
│   └── utils.py             # Custom operational utility helpers
├── tests/                   # Automated tests suite
└── README.md                # Root user guide
```

---

## Directory Responsibilities

* **`config/`**: Retains user configs, environment settings, and authorization secrets.
* **`data/`**: Central file storage categorized by data stage.
* **`docs/`**: Engineering standard documents and task definitions.
* **`prompts/`**: Stores LLM system instruction sets.
* **`src/`**: Houses compilation logical steps.
* **`tests/`**: Contains verification scripts.
