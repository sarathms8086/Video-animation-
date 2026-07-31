# Dynamic Gemini Model Discovery & Registry

This document details the registry, caching structures, validation gates, and fallback behaviors implemented in [src/providers/model_registry.py](file:///D:/Video%20Automation/src/providers/model_registry.py).

---

## 1. Discovery Behavior

The registry retrieves available models from the Google API dynamically using the `Client.models.list()` call.

To maintain consistency:
* **Prefix Stripping**: Retrieves `models/gemini-1.5-flash` but strips `"models/"` prefix to handle naming conventions uniformly as `gemini-1.5-flash`.
* **Generation Method Filter**: Only registers models containing `"generateContent"` in their `supported_generation_methods` metadata.

---

## 2. API Caching

To avoid repeatedly calling lists API:
* List calls are cached in memory in `_cached_models` on the `GeminiModelRegistry` instance.
* Use `registry.list_models(force_refresh=True)` to bypass cache and query the endpoint again.

---

## 3. Fallback Hierarchy

If the model defined in the environment variable `AI_MODEL` is missing/unsupported:
1. **Fallback default swap**: Searches the discovered list for default options (e.g., `gemini-1.5-flash`).
2. **First alternative**: Falls back to the first available text-generation model in the returned list.
3. **Registry Exception**: If no models are returned or fallback fails, validation fails.

---

## 4. Startup gate formatting

If model validation fails at startup inside `main.py`, a clean comparing error displays before orchestration starts:

```text
Pipeline orchestration run failed: Configured model:
gemini-invalid

Available models:
  - gemini-1.5-flash
  - gemini-1.5-pro
```
This fails fast, showing all available models for easy troubleshooting.
