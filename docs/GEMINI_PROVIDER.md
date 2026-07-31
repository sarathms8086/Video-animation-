# Native Gemini Provider Migration

This document explains the integration of the official Google GenAI SDK (`google-genai`) in [src/ai_provider.py](file:///D:/Video%20Automation/src/ai_provider.py).

---

## 1. Architecture

We replaced the legacy OpenAI compatibility layer client with the native Google GenAI client, resolving API differences, structured output parsing failures, and bad model endpoint issues.

```
  [AIEngine] ──► [GeminiProvider] ──► [google-genai SDK] ──► [Google Gemini API]
```

---

## 2. SDK Usage & Configurations

Ensure the `.env` settings map the correct API key:
```text
GEMINI_API_KEY=AIzaSy...
AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-flash
```

---

## 3. Supported Models

We support native models:
* **`gemini-1.5-flash`** (Default: High speed, low latency).
* **`gemini-1.5-pro`** (High reasoning, detailed story generation).

---

## 4. Structured Output Integration

We configure the native JSON generation schema passing Pydantic class structures directly to `response_schema` parameter inside `GenerateContentConfig`:
```python
config = types.GenerateContentConfig(
    response_mime_type="application/json",
    response_schema=response_model,
)
```

---

## 5. Troubleshooting & Exception Mapping

Native Google errors are intercepted and wrapped inside specific custom exceptions derived from `AIProviderError`:

| Exception Class | Triggers | Details |
| --- | --- | --- |
| `GeminiAPIKeyError` | Invalid key / 400 Bad credentials | Check API Key value in `.env` |
| `GeminiQuotaError` | Exhausted project API quotas / 429 | Project limits reached |
| `GeminiRateLimitError` | Rate limits exceeded / 429 | Wait before requesting again |
| `GeminiModelError` | Model unsupported or not found / 404 | Confirm model name spelling |
| `GeminiSafetyError` | Safety blocked prompts | Clean input request text |
| `GeminiTimeoutError` | Connection timeout / network issues | Retry request call |
