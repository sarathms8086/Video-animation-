# Unified Model Resolution Architecture

This document describes the unified model resolution flow implemented in [src/ai_provider.py](file:///D:/Video%20Automation/src/ai_provider.py).

---

## 1. Unified Resolution Flow

Model resolution is centralized via the Model Registry, making the resolved model the single source of truth. Providers never independently override or select their own defaults.

```
  [Configuration (.env)] 
          │
          ▼
  [Model Registry] ──► (Resolves Fallback) ──► [Resolved Model]
                                                      │
                                                      ▼
  [Pipeline Engine] ◄── [Provider Instance] ◄── [Provider Factory]
```

---

## 2. Factory Injection

The provider factory `get_provider(provider_name)` dynamically resolves the configured model against the registry and injects the resolved model parameter into the constructor of the concrete provider class:

```python
resolved_model = registry.get_default_model()
return GeminiProvider(api_key=api_key, model=resolved_model)
```

---

## 3. Provider Parameter Specifications

We removed all hardcoded defaults inside provider class constructors to ensure config is the sole model directory controller:
* **OpenAIProvider**: Model parameter is optional, defaulting to `CONFIG.ai_engine.model`.
* **AnthropicProvider**: Model parameter is optional, defaulting to `CONFIG.ai_engine.model`.
* **GeminiProvider**: Model parameter is optional, defaulting to the resolved model returned by the model registry or `CONFIG.ai_engine.model`.

---

## 4. Startup Logging Output

Upon execution, the pipeline outputs clear startup resolution telemetry logs matching the format below:

```text
2026-07-30 07:05:44,380 [INFO] main_pipeline: Provider:
Gemini

2026-07-30 07:05:44,381 [INFO] main_pipeline: Configured:
gemini-1.5-flash

2026-07-30 07:05:44,381 [INFO] main_pipeline: Resolved:
gemini-2.0-flash
```
