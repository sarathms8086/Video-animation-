# TASK-003 – Core Domain Model

## Objective

Create the central domain model for the entire application.

This task is architecture-focused.

No AI logic.

No API calls.

No prompt generation.

No markdown generation.

Only domain models and project structure.

---

# Goal

Every future module must exchange information using a single Project object.

Instead of passing dictionaries between modules, pass strongly typed Pydantic models.

---

# Create / Expand Models

Expand models.py.

Create the following Pydantic models.

---

## Project

Represents one analyzed YouTube video.

Suggested fields

- id
- created_at
- updated_at
- source_url
- title
- language
- metadata
- story
- characters
- scenes
- prompts
- assets
- narration
- output

---

## Metadata

Contains

- youtube_id
- channel
- duration
- upload_date
- subtitle_language
- video_resolution

---

## Story

Move Story fields from TASK-002.

Ensure Story is reusable.

---

## Character

Expand Character model.

Suggested fields

- id
- name
- role
- species
- gender
- age_group
- personality
- appearance
- clothing
- colors
- accessories
- expressions
- voice
- relationships

---

## Appearance

Nested model.

Suggested

- fur_color
- eye_color
- body_shape
- hairstyle
- height
- texture

---

## Scene

Suggested

- id
- title
- summary
- narration
- duration
- location
- environment
- mood
- characters
- actions
- dialogue
- camera
- lighting
- sound_effects

---

## Prompt

Suggested

- image_prompt
- video_prompt
- negative_prompt
- style
- quality

---

## Asset

Suggested

- images
- videos
- audio
- subtitles
- transcript

---

## Narration

Suggested

- narrator
- language
- script
- estimated_duration

---

## Output

Suggested

- markdown
- json
- pdf
- final_video

---

# Relationships

Project

contains

Metadata

Story

Characters

Scenes

Assets

Output

No circular references.

---

# Serialization

Every model must support

model_dump()

model_dump_json()

model_validate()

---

# Validation

Use Pydantic validation.

Avoid Any wherever possible.

Use Optional only when necessary.

---

# Documentation

Update

DATA_MODELS.md

ARCHITECTURE.md

README.md

---

# Tests

Create

tests/test_models.py

Verify

serialization

validation

nested models

---

# Coding Standards

Type hints

Docstrings

PEP8

No business logic.

No API calls.

No file IO.

---

# Acceptance Criteria

All models import successfully.

Project object validates.

Nested serialization works.

Tests pass.

No lint errors.

Ready for TASK-004.
