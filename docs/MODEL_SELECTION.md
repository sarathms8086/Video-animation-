# Smart Gemini Model Selection

This document describes the capability-aware filtering filters, priority rankings, and fallback rules implemented in [src/providers/model_selector.py](file:///D:/Video%20Automation/src/providers/model_selector.py).

---

## 1. Capability-Aware Filtering Filters

To prevent selecting specialized, preview, or retired endpoints, the selection logic applies five dynamic filters:

1. **Text Generation capability**: Requires `"generateContent"` action in the model's metadata actions list.
2. **Specialized model exclusions**: Filters out non-text endpoints containing keywords in their names:
   * **Image generation/editing**: `image`
   * **Text-to-speech**: `tts`
   * **Robotics**: `robotics`, `er-`
   * **Computer actions**: `computer-use`, `computer_use`
   * **Other non-LLMs**: `veo`, `lyria`, `banana`
3. **Preview model exclusion by default**: Filters out names containing `preview`, unless explicitly requested.
4. **Retired models**: Filters out retired models like `gemini-2.5-flash` or name containing `retired`/`deprecated`.

---

## 2. Priority Ranking

If `AI_MODEL=auto` or the configured model is unsupported, models are evaluated in this exact preference priority:

1. **`gemini-2.0-flash`** (High speed, stable, recommended)
2. **`gemini-3.5-flash`** (Latest generation mid-size stable)
3. **`gemini-2.5-pro`** (High reasoning stable)
4. **`gemini-pro-latest`** (Stable legacy pro model fallback)

---

## 3. Startup Logging Format

Startup output logs details regarding selection reason and action sets dynamically:

```text
2026-07-30 07:14:46,561 [INFO] main_pipeline: Provider:
Gemini

2026-07-30 07:14:46,561 [INFO] main_pipeline: Configured:
auto

2026-07-30 07:14:46,562 [INFO] main_pipeline: Resolved:
gemini-2.0-flash

2026-07-30 07:14:46,562 [INFO] main_pipeline: Reason for selection:
Configured model 'auto' fell back to highest preference stable text-generation model 'gemini-2.0-flash'.

2026-07-30 07:14:46,563 [INFO] main_pipeline: Supported methods:
['generateContent', 'countTokens', 'createCachedContent', 'batchGenerateContent']
```
