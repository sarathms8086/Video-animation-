# TASK-007 – Scene Generation Engine

## Objective

Implement the Scene Generation Engine.

The Scene Generation Engine converts a StoryPlan into a detailed sequence of structured Scene objects.

This module is responsible for defining WHAT happens in each scene.

It must NOT generate image prompts.

It must NOT generate video prompts.

It must NOT generate markdown.

It must only populate Project.scenes.

---

# Goal

Input

- Project.story
- Project.characters
- Project.story_plan

Output

- Project.scenes

---

# Architecture

SceneGenerator

↓

Prompt Loader

↓

Prompt Renderer

↓

AI Engine

↓

Validator

↓

Scene Models

↓

Project.scenes

SceneGenerator must use the AI Engine from TASK-004.

Never call providers directly.

---

# Prompt

Create

prompts/
    scene_generation/
        v1.md

The prompt must request structured JSON only.

No markdown.

No explanations.

---

# Expand Models

If required, expand the Scene model.

Suggested fields

- id
- sequence_number
- title
- purpose
- summary
- narration
- dialogue
- duration
- location
- environment
- time_of_day
- mood
- emotional_beat
- involved_characters
- actions
- props
- continuity_notes
- transition
- camera_notes (high level only)

The model should remain provider-agnostic.

---

# Scene Rules

Each generated scene should:

- Follow the StoryPlan exactly.
- Maintain character consistency using Project.characters.
- Preserve chronological order.
- Avoid inventing new plot points.
- Include enough detail for future prompt generation.
- Keep descriptions implementation-neutral (not image-specific).

---

# Validation

Validate every Scene using Pydantic.

Reject malformed responses.

Raise descriptive exceptions.

---

# Project Integration

Store the generated scenes in:

Project.scenes

Do not write files.

Do not generate markdown.

---

# Logging

Log:

- total scenes generated
- execution time
- provider
- validation failures

Never log API keys.

---

# Tests

Create

tests/test_scene_generator.py

Use a mocked AI Engine.

Test:

- valid scene list
- empty response
- invalid JSON
- validation errors
- multiple scene counts

---

# Documentation

Create

docs/SCENE_GENERATION.md

Explain:

- purpose
- workflow
- relationship with Story Planner
- relationship with Prompt Generator

Update:

- README.md
- ROADMAP.md
- ARCHITECTURE.md
- DATA_MODELS.md

---

# Coding Standards

- Python 3.10+
- Type hints
- Docstrings
- Dependency Injection
- PEP8
- No provider-specific code

---

# Acceptance Criteria

- SceneGenerator imports successfully.
- Uses AI Engine.
- Returns validated Scene models.
- Updates Project.scenes.
- Tests pass.
- Project builds successfully.
- Ready for TASK-008.
