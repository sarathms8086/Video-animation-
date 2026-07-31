# TASK-012 – Configuration and API Key Management

## Objective

Refactor the application configuration system to securely load API keys from environment variables instead of hardcoded defaults.

This task improves security, portability, and production readiness.

---

# Problem

Current implementation stores empty default strings inside `ApiKeysConfig`.

Example:

```python
class ApiKeysConfig(BaseModel):
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""
```

As a result:

- GeminiProvider receives an empty API key.
- OpenAI compatibility client falls back to environment lookup.
- Runtime fails with misleading credential errors.
- Secrets cannot be managed securely.

---

# Objectives

Implement a proper configuration loading system.

Requirements:

- Load API keys from `.env`
- Never hardcode secrets
- Validate configuration on startup
- Produce provider-specific error messages
- Keep configuration provider-agnostic

---

# Dependencies

Install:

```bash
python-dotenv
```

---

# Create

Project root:

```
.env.example
```

Contents:

```text
GEMINI_API_KEY=
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-flash
```

Do NOT commit `.env`.

Ensure `.gitignore` contains:

```
.env
```

---

# Refactor config.py

Load environment variables during startup.

API keys must come from environment variables instead of hardcoded strings.

Configuration must expose:

- provider
- model
- API keys
- paths

through the existing `CONFIG` object.

---

# Validation

During application startup:

Validate:

- selected provider
- required API key
- model name

If validation fails:

Raise clear provider-specific exceptions.

Example:

```
Gemini API key not found.

Please configure GEMINI_API_KEY in your .env file.
```

Do NOT display:

```
OPENAI_API_KEY missing
```

when Gemini is selected.

---

# Provider Improvements

Refactor providers.

Instead of:

```python
if api_key:
    client = ...
else:
    client = None
```

Validate immediately.

Example:

```
if not api_key:
    raise ConfigurationError(...)
```

Client objects should never be created with missing credentials.

---

# Logging

At startup log:

Provider

Model

Configuration loaded successfully

Never log API keys.

Never log secret values.

---

# Tests

Create:

```
tests/test_configuration.py
```

Test cases:

✓ .env loads correctly

✓ Gemini provider loads key

✓ Missing Gemini key raises proper exception

✓ Missing OpenAI key raises proper exception

✓ Unsupported provider raises exception

✓ CONFIG initializes successfully

---

# Documentation

Create:

```
docs/CONFIGURATION.md
```

Include:

- Configuration architecture
- .env usage
- Provider selection
- API key management
- Security recommendations
- Troubleshooting

Update:

- README.md
- ARCHITECTURE.md
- ROADMAP.md
