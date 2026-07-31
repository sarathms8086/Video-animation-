# TASK-001 – Project Foundation & Architecture

## Project

AI Children's Story Video Automation Platform

---

# Objective

You are a Senior Python Software Engineer.

Your task is NOT to build the complete application.

Your task is ONLY to create a professional, scalable foundation for the project.

Follow clean architecture principles.

The code should be production-quality.

Python version:
3.10+

---

# Existing Environment

Already Installed

- Python
- yt-dlp
- FFmpeg
- pip
- OpenAI SDK
- Anthropic SDK
- Rich
- Pydantic
- python-dotenv

Do NOT reinstall anything.

---

# Current Folder

Project Root

D:\Video Automation

---

# Goal

Prepare the project for future AI development.

Do NOT implement AI logic yet.

Only prepare the structure.

---

# Folder Structure

The final structure should become:

Video Automation/

    .venv/

    config/

    data/

        videos/

        subtitles/

        transcripts/

        markdown/

        characters/

        output/

    docs/

        tasks/

    prompts/

    src/

    tests/

    README.md

---

# Create Files

Inside src/

main.py

config.py

utils.py

transcript_loader.py

story_analyzer.py

character_extractor.py

scene_generator.py

prompt_generator.py

markdown_writer.py

models.py

ai_provider.py

---

# Responsibilities

main.py

Entry point only.

No business logic.

Only orchestrates modules.

------------------------------------

transcript_loader.py

Responsible ONLY for

- reading subtitle files
- cleaning subtitles
- exporting transcript

No AI.

------------------------------------

story_analyzer.py

Placeholder only.

Do NOT implement AI.

Create interface only.

------------------------------------

character_extractor.py

Placeholder only.

------------------------------------

scene_generator.py

Placeholder only.

------------------------------------

prompt_generator.py

Placeholder only.

------------------------------------

markdown_writer.py

Placeholder only.

------------------------------------

models.py

Create Pydantic models only.

Example

Story

Character

Scene

Project

Use empty placeholders.

------------------------------------

ai_provider.py

Create abstract interface.

Future support

OpenAI

Claude

Gemini

No implementation.

Only architecture.

------------------------------------

config.py

Load settings from

config/settings.json

Use pathlib.

------------------------------------

utils.py

General reusable helper functions.

Only placeholders.

---

# Coding Standards

Use

- pathlib
- dataclasses when appropriate
- pydantic
- type hints
- docstrings
- PEP8

Avoid

os.path

Avoid

global variables

Avoid

hardcoded paths

---

# Imports

Every module should import successfully.

Running

python src/main.py

must not throw import errors.

---

# README

Generate a professional README containing

Project overview

Architecture

Folder structure

Roadmap

Installation

How to run

Future modules

---

# Documentation

Generate

docs/

ARCHITECTURE.md

ROADMAP.md

CODING_STANDARDS.md

FOLDER_STRUCTURE.md

---

# Architecture

Follow modular architecture.

Each module should have ONE responsibility.

---

# DO NOT

Do NOT generate AI prompts.

Do NOT analyze stories.

Do NOT create markdown output.

Do NOT call OpenAI.

Do NOT implement business logic.

This task is architecture only.

---

# Acceptance Criteria

The following command executes successfully

python src/main.py

Folder structure matches specification.

README exists.

Documentation exists.

All modules import correctly.

No syntax errors.

Project is ready for TASK-002.

---

# Deliverables

Updated folder structure.

Python package structure.

Documentation.

README.

No AI implementation.

Only architecture.
