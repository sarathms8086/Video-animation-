# TASK-006 – Story Planning Engine

## Objective

Implement the Story Planning Engine.

This module is responsible for converting a story into a structured production plan before scene generation.

It does NOT generate cinematic prompts.

It does NOT generate images.

It does NOT generate videos.

Its only responsibility is planning.

---

# Goal

Input

Project.story

Project.characters

Transcript

Output

Project.story_plan

---

# Architecture

StoryPlanner

↓

Prompt Loader

↓

Prompt Renderer

↓

AI Engine

↓

Validator

↓

StoryPlan Model

↓

Project.story_plan

The Story Planner must never call AI providers directly.

Only use the AI Engine.

---

# Prompt

Create

prompts/
    story_planning/
        v1.md

The prompt should request structured JSON only.

---

# Create Models

Expand models.py with:

## StoryPlan

Suggested fields

- title
- estimated_scene_count
- estimated_duration
- pacing
- target_audience
- narrative_structure
- production_notes
- scene_outline

---

## SceneOutline

Suggested fields

- scene_number
- title
- purpose
- summary
- estimated_duration
- involved_characters
- emotional_tone
- transition_to_next

---

# Story Planning Rules

The planner should:

- Preserve the original story
- Avoid inventing new plot points
- Maintain logical pacing
- Balance dialogue and action
- Ensure a clear beginning, middle, and ending
- Produce scene outlines only (not full scenes)

---

# Validation

Validate StoryPlan using Pydantic.

Reject malformed responses.

Raise descriptive exceptions.

---

# Project Integration

Store the result in

Project.story_plan

Do not generate scenes yet.

---

# Logging

Log:

- estimated scenes
- estimated duration
- execution time
- provider
- validation errors

---

# Tests

Create

tests/test_story_planner.py

Use mocked AI Engine.

Test:

- valid plan
- invalid JSON
- empty response
- validation failure
- multiple pacing styles

---

# Documentation

Create

docs/STORY_PLANNER.md

Explain:

- role in pipeline
- planning strategy
- relationship with Scene Generator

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

- StoryPlanner imports successfully.
- Uses AI Engine.
- Returns validated StoryPlan.
- Updates Project.story_plan.
- Tests pass.
- Project builds successfully.
- Ready for TASK-007.
