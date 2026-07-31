# TASK-002 – Story Analyzer

## Objective

Implement the Story Analyzer module.

The Story Analyzer is responsible ONLY for understanding the story.

It must NOT generate prompts.

It must NOT generate scenes.

It must NOT generate markdown.

It must NOT perform image generation.

---

## Goal

Input

Clean transcript text

Output

Validated Story object

---

## Responsibilities

Read transcript text.

Construct AI request.

Call AIProvider.

Receive JSON response.

Validate response using Pydantic.

Return Story model.

No printing.

No file writing.

No markdown.

---

## Architecture

StoryAnalyzer

↓

AIProvider

↓

Provider

↓

LLM

StoryAnalyzer must never directly call OpenAI.

Only AIProvider.

---

## Configuration

Read provider settings from

config/settings.json

Support

OpenAI

Claude

Gemini

Do not hardcode provider names.

---

## Prompt

Store prompts separately.

Create

prompts/story_analysis.md

Do not hardcode prompts in Python.

---

## Models

Expand Story model.

Suggested fields

title

summary

theme

moral

target_age

setting

genre

tone

language

estimated_duration

characters

story_structure

story_arc

main_conflict

resolution

learning_objectives

---

## Validation

Use Pydantic.

Reject invalid responses.

Raise descriptive exceptions.

---

## Error Handling

Handle

missing transcript

invalid JSON

provider failure

timeout

validation failure

---

## Logging

Use logging module.

No print statements.

---

## Tests

Create

tests/test_story_analyzer.py

Use mocked AIProvider.

Never call real APIs during tests.

---

## Documentation

Update

README

ROADMAP

ARCHITECTURE

---

## Coding Standards

Type hints

Docstrings

Dependency Injection

pathlib

PEP8

No duplicated code.

---

## Acceptance Criteria

StoryAnalyzer imports successfully.

Uses AIProvider abstraction.

Returns validated Story object.

No provider-specific logic.

No syntax errors.

Unit tests pass.

Project builds successfully.

Ready for TASK-003.
