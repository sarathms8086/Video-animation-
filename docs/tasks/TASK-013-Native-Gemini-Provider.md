# TASK-013 – Native Gemini Provider Migration

## Objective

Replace the current Gemini OpenAI compatibility implementation with the official Google GenAI SDK.

The provider abstraction must remain unchanged.

Only the internal GeminiProvider implementation should change.

---

# Background

Current implementation uses:

OpenAI SDK

↓

Gemini OpenAI Compatibility Endpoint

This introduces compatibility issues including:

- unsupported model names
- API differences
- structured output limitations
- confusing error messages

---

# Goal

Use the official Google GenAI SDK.

Provider interface must remain identical.

StoryAnalyzer and all downstream modules must require zero changes.

---

# Install

google-genai

(or the current officially supported Google Gemini SDK)

---

# Refactor

GeminiProvider

Replace:

OpenAI client

With:

Google GenAI client

---

# Preserve Interface

Do NOT change:

generate_text()

generate_structured_output()

Factory pattern

AIProvider interface

Pipeline

StoryAnalyzer

---

# Structured Output

Implement JSON generation compatible with existing Pydantic models.

The provider should:

Generate JSON

↓

Validate using Pydantic

↓

Return typed models

---

# Error Handling

Provider-specific exceptions.

Examples:

Invalid API Key

Quota exceeded

Unsupported model

Safety blocked

Rate limit

Network timeout

---

# Logging

Log:

Provider

Model

Latency

Token usage (if available)

Never log prompts or API keys.

---

# Tests

Create:

tests/test_gemini_provider.py

Test:

✓ text generation

✓ structured output

✓ invalid API key

✓ invalid model

✓ timeout

✓ JSON parsing

---

# Documentation

Create:

docs/GEMINI_PROVIDER.md

Include:

Architecture

SDK usage

Configuration

Supported models

Structured output

Troubleshooting

Update:

README.md

ARCHITECTURE.md

ROADMAP.md

---

# Acceptance Criteria

✓ Official Google SDK

✓ Existing AIProvider interface preserved

✓ StoryAnalyzer unchanged

✓ Pipeline unchanged

✓ Structured output works

✓ Tests pass

✓ End-to-End pipeline reaches StoryAnalyzer successfully
