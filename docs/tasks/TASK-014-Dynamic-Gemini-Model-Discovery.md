# TASK-014 – Dynamic Gemini Model Discovery

## Objective

Replace hardcoded Gemini model names with automatic model discovery and validation.

The application should determine whether the configured model exists before starting the AI pipeline.

---

# Problem

Current implementation uses:

gemini-1.5-flash

This model may not exist or may be unavailable depending on the Google API version or account.

Hardcoding model names makes the application fragile.

---

# Goals

Implement automatic Gemini model discovery.

If the configured model exists:

- use it

If not:

- list all available models
- log supported models
- choose a configured fallback if appropriate
- otherwise fail with a clear error

---

# Implementation

Create:

src/providers/model_registry.py

Responsibilities:

- retrieve available Gemini models
- cache results
- expose helper methods

Example API:

- list_models()
- is_supported(model_name)
- get_default_model()

---

# Startup Validation

Before PipelineOrchestrator starts:

Validate:

- provider
- configured model
- API key

If model is unavailable:

Display:

Configured model:

gemini-1.5-flash

Available models:

...

instead of an HTTP 404.

---

# Configuration

Support:

AI_PROVIDER=gemini

AI_MODEL=gemini-2.5-flash

Fallback model optional.

---

# Logging

Log:

Provider

Configured model

Resolved model

Available model count

Never log secrets.

---

# Tests

Create:

tests/test_model_registry.py

Test:

- model discovery
- valid model
- invalid model
- fallback model
- empty list
- API failure

---

# Documentation

Create:

docs/MODEL_REGISTRY.md

Update:

README.md

ARCHITECTURE.md

ROADMAP.md

---

# Acceptance Criteria

✓ Models discovered dynamically

✓ Model validated before first request

✓ Clear error messages

✓ No hardcoded Gemini dependency

✓ Pipeline starts only with a valid model
