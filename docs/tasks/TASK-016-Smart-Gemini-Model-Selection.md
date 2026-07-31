# TASK-016 – Smart Gemini Model Selection

## Objective

Implement intelligent Gemini model selection based on model capabilities instead of hardcoded names or simple fallbacks.

---

## Problem

The Gemini Models API returns many models:

- Preview
- Retired
- Image
- TTS
- Robotics
- Computer Use
- General Text

Not every returned model supports standard text generation.

Selecting the first available model causes runtime failures.

---

## Goals

Implement a ModelSelector component.

Responsibilities:

- Discover models
- Inspect supported methods/capabilities
- Exclude deprecated models
- Exclude preview models by default
- Exclude image-only models
- Exclude TTS-only models
- Exclude robotics/computer-use models
- Prefer stable text-generation models

---

## Selection Order

If available:

1. Configured model
2. gemini-2.0-flash
3. gemini-3.5-flash
4. gemini-2.5-pro
5. gemini-pro-latest

Only choose models that support text generation.

---

## Configuration

Support:

AI_PROVIDER=gemini

AI_MODEL=auto

When AI_MODEL=auto:

Use automatic selection.

When AI_MODEL is explicitly specified:

Validate it.

---

## Logging

Display:

Configured model

Resolved model

Reason for selection

Supported methods

---

## Tests

Create:

tests/test_model_selector.py

Test:

- auto selection
- explicit model
- deprecated model
- preview exclusion
- capability filtering
- API failure

---

## Documentation

Create:

docs/MODEL_SELECTION.md

Update:

README.md

ARCHITECTURE.md

ROADMAP.md

---

## Acceptance Criteria

✓ Automatic model selection

✓ Capability-aware filtering

✓ No retired models

✓ No image-only models

✓ Stable startup
