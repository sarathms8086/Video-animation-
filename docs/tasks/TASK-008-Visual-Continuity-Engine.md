# TASK-008 – Visual Continuity Engine

## Objective

Implement the Visual Continuity Engine.

This module creates a reusable Visual Bible for every character, environment, prop, and recurring asset.

The Visual Bible becomes the single source of truth for all future prompt generation.

This module does NOT generate image prompts.

It prepares reusable visual references.

---

# Goal

Input

- Project.characters
- Project.story
- Project.scenes

Output

- Project.visual_bible

---

# Architecture

VisualContinuityEngine

↓

Prompt Loader

↓

Prompt Renderer

↓

AI Engine

↓

Validator

↓

VisualBible Models

↓

Project.visual_bible

---

# Prompt

Create

prompts/
    visual_continuity/
        v1.md

Prompt must request JSON only.

---

# Create Models

Expand models.py.

Create

VisualBible

CharacterVisual

EnvironmentVisual

PropVisual

StyleGuide

ColorPalette

NegativePromptRules

LightingProfile

CameraStyle

AnimationStyle

---

## CharacterVisual

Suggested fields

- character_id
- canonical_description
- clothing
- accessories
- body_proportions
- colors
- expressions
- pose_reference
- style_notes
- negative_rules

---

## EnvironmentVisual

Suggested fields

- id
- name
- description
- vegetation
- architecture
- weather
- season
- recurring_objects
- lighting
- atmosphere

---

## StyleGuide

Suggested fields

- animation_style
- rendering_style
- aspect_ratio
- camera_language
- lens_style
- shading
- color_theme

---

# Rules

The Visual Bible must

- eliminate inconsistencies
- reuse canonical descriptions
- avoid scene-specific details
- define reusable assets

---

# Validation

Validate all models using Pydantic.

---

# Integration

Store inside

Project.visual_bible

---

# Logging

Log

- characters processed
- environments processed
- execution time

---

# Tests

Create

tests/test_visual_continuity.py

Mock AI Engine.

Test

- valid bible
- invalid JSON
- empty response
- validation failures

---

# Documentation

Create

docs/VISUAL_BIBLE.md

Update

README.md

ROADMAP.md

ARCHITECTURE.md

DATA_MODELS.md

---

# Coding Standards

- Python 3.10+
- Type hints
- Dependency Injection
- No provider-specific logic
- PEP8

---

# Acceptance Criteria

VisualContinuityEngine imports successfully.

Uses AI Engine.

Returns validated VisualBible.

Updates Project.visual_bible.

Tests pass.

Project builds successfully.

Ready for TASK-009.
