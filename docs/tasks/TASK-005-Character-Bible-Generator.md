# TASK-005 – Character Bible Generator

## Objective

Implement the Character Bible Generator.

The Character Bible is one of the core assets of the application.

Its purpose is to produce a consistent, reusable, structured description of every character in the story.

Future modules (Scene Generator, Prompt Generator, Image Generator, Video Generator) MUST use the Character Bible instead of inventing character descriptions.

---

# Goal

Input

Project.story

Transcript

Output

Project.characters

Each character must be represented as a strongly typed Character model.

---

# Architecture

CharacterBibleGenerator

↓

Prompt Loader

↓

Prompt Renderer

↓

AI Engine

↓

Validator

↓

Character Models

↓

Project.characters

The generator must never call AI providers directly.

Only use the AI Engine created in TASK-004.

---

# Prompt

Create

prompts/
    character_extraction/
        v1.md

Prompt should request structured JSON only.

No markdown.

No prose.

No explanations.

---

# Character Model

Expand the Character model if required.

Suggested fields

id

name

role

importance

species

gender

age_group

personality

appearance

clothing

accessories

primary_colors

secondary_colors

body_shape

eye_color

fur_color

skin_color

hair

facial_features

voice

speech_style

typical_expressions

emotions

strengths

weaknesses

relationships

first_appearance

notes

---

# Appearance

Expand nested Appearance model.

Suggested fields

head

body

legs

hands

tail

ears

nose

eyes

texture

height

weight

silhouette

---

# Character Bible Rules

Every character should include

Visual Identity

Behavior Identity

Personality

Speech Pattern

Relationship Graph

Prompt Reference

The description must be reusable across every scene.

No scene-specific details.

---

# Validation

Validate every generated character using Pydantic.

Reject malformed responses.

Raise descriptive exceptions.

---

# Project Integration

Store generated characters inside

Project.characters

Do not write files.

Do not generate markdown.

Only update the Project object.

---

# Logging

Log

number of detected characters

execution time

validation errors

provider

Never log API keys.

---

# Tests

Create

tests/test_character_generator.py

Use mocked AI Engine.

Never call real APIs.

Test

single character

multiple characters

invalid JSON

empty response

validation failure

---

# Documentation

Create

docs/CHARACTER_BIBLE.md

Explain

purpose

workflow

integration

future usage

Update

README

ROADMAP

ARCHITECTURE

DATA_MODELS

---

# Coding Standards

Python 3.10+

Type hints

Docstrings

Dependency Injection

PEP8

No duplicated logic

No provider-specific code

---

# Acceptance Criteria

CharacterBibleGenerator imports successfully.

Uses AI Engine.

Returns validated Character models.

Updates Project.characters.

Tests pass.

Project builds successfully.

Ready for TASK-006.
