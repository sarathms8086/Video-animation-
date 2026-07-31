# TASK-015 – Unified Model Resolution

## Objective

Centralize model resolution so that every AI provider uses the resolved model returned by the Model Registry.

---

# Problem

Current flow:

Configuration

↓

Model Registry

↓

Resolved Model

↓

GeminiProvider

↓

Uses original configured model

This creates inconsistencies.

---

# Goal

The resolved model becomes the single source of truth.

No provider should independently choose or override a model.

---

# Architecture

Configuration

↓

Model Registry

↓

Resolved Model

↓

Provider Factory

↓

Provider

↓

Pipeline

---

# Responsibilities

Model Registry

- validate configured model
- discover supported models
- resolve fallback
- expose resolved model

Provider Factory

- request resolved model
- inject resolved model into provider

Providers

- use injected model only
- never override

---

# Remove

Hardcoded model names inside providers.

Examples:

model="gemini-1.5-flash"

model="gpt-4o-mini"

These belong in configuration.

---

# Logging

Display:

Configured Model

Resolved Model

Provider

Startup should clearly show:

Configured:

gemini-1.5-flash

Resolved:

gemini-2.0-flash

Provider:

Gemini

---

# Tests

Create:

tests/test_model_resolution.py

Test:

✓ valid model

✓ fallback

✓ unsupported model

✓ provider receives resolved model

✓ pipeline receives resolved model

---

# Documentation

Create:

docs/MODEL_RESOLUTION.md

Update:

README.md

ARCHITECTURE.md

ROADMAP.md

---

# Acceptance Criteria

✓ Single model source of truth

✓ Providers receive resolved model

✓ No hardcoded models

✓ Registry controls model selection

✓ Pipeline uses resolved model consistently
