# TASK-004 – AI Pipeline Engine

## Objective

Build the reusable AI execution engine for the application.

This engine will become the ONLY component allowed to communicate with AI providers.

Future modules (StoryAnalyzer, CharacterExtractor, SceneGenerator, PromptGenerator, etc.) must never call OpenAI, Claude, or Gemini directly.

---

# Goal

Create a generic AI pipeline capable of

- loading prompts
- rendering templates
- sending requests
- validating responses
- retrying failures
- logging requests
- returning typed Pydantic models

No business logic.

Only infrastructure.

---

# Folder Structure

Create

src/
    ai/
        __init__.py
        engine.py
        prompt_loader.py
        prompt_renderer.py
        response_parser.py
        validator.py
        retry.py
        exceptions.py

---

# Responsibilities

## engine.py

Central orchestrator.

Pipeline

Prompt

↓

Render Variables

↓

Provider

↓

Response

↓

Validation

↓

Typed Model

---

## prompt_loader.py

Load prompt templates from

prompts/

Support

.md

.txt

Future support

.jinja2

Use pathlib only.

---

## prompt_renderer.py

Replace variables inside prompts.

Example

{{story}}

{{language}}

{{target_age}}

Do NOT hardcode prompts.

---

## response_parser.py

Parse

JSON

Markdown

Plain text

Initially support JSON.

Architecture must allow future parsers.

---

## validator.py

Validate responses using Pydantic.

Return typed objects.

Raise descriptive exceptions.

---

## retry.py

Implement configurable retry strategy.

Support

max_attempts

backoff

timeout

Future support exponential backoff.

---

## exceptions.py

Create custom exceptions.

AIProviderError

PromptError

ValidationError

ParsingError

RetryExceededError

---

# Logging

Create structured logging.

Log

provider

model

execution time

retry count

tokens if available

Never log API keys.

---

# Configuration

Read from

config/settings.json

Suggested fields

provider

model

temperature

max_tokens

timeout

retry_attempts

---

# Dependency Injection

Engine must receive AIProvider via constructor.

No singleton.

No globals.

---

# Tests

Create

tests/test_ai_engine.py

Mock AIProvider.

Never call real APIs.

Test

prompt loading

rendering

retry

validation

exceptions

---

# Documentation

Create

docs/AI_PIPELINE.md

Explain

flow

components

future extensions

Update

README

ROADMAP

ARCHITECTURE

---

# Coding Standards

Python 3.10+

Type hints

Docstrings

PEP8

pathlib

logging

No duplicated logic

---

# Acceptance Criteria

Engine imports successfully.

Prompt loading works.

Template rendering works.

Mock provider works.

Validation works.

Retry works.

Tests pass.

No syntax errors.

Ready for TASK-005.
