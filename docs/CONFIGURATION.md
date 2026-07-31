# Secure Configuration & API Key Management

This document details the configuration system structure, environment variables configuration, startup validation gates, and security guidelines located under `src/config.py`.

---

## 1. Configuration Architecture

The configuration settings are validated using Pydantic schemas defined in [src/config.py](file:///D:/Video%20Automation/src/config.py):

* **`AppConfig`**: Top level settings registry containing API keys, paths, and AI engine parameters.
* **`ApiKeysConfig`**: Captures `openai_api_key`, `anthropic_api_key`, and `gemini_api_key`.
* **`PathsConfig`**: Tracks pipeline output directories structures.
* **`AIEngineConfig`**: Stores defaults for temperature, retry counts, and AI provider selections.

---

## 2. Environment Variables & `.env` File Usage

At startup, the configuration manager loads `.env` files dynamically using `python-dotenv`. Environment parameters override config file values and defaults:

```text
# .env file template
GEMINI_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Select target provider (gemini, openai, claude)
AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-flash
```

---

## 3. Startup Validation Gates

To ensure credentials configuration issues fail fast, the platform runs `validate_config(config)` at startup. 

Validation checks are provider-aware, throwing descriptive exceptions on failure:
* **Gemini validation**: If `AI_PROVIDER=gemini` is selected, it raises a `ConfigurationError` if `GEMINI_API_KEY` is missing or empty.
* **OpenAI validation**: Checks `OPENAI_API_KEY`.
* **Anthropic validation**: Checks `ANTHROPIC_API_KEY`.

Example error raised:
```text
Gemini API key not found. Please configure GEMINI_API_KEY in your .env file.
```

---

## 4. Security Recommendations

* **Never commit `.env`**: Secret keys must remain strictly local.
* **`.gitignore` enforcement**: Confirm that `.env` is listed inside [./.gitignore](file:///D:/Video%20Automation/.gitignore).
* **Logging limits**: Logs must never write out or print raw key credentials. Startup outputs show selected provider and models only.
