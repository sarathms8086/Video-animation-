# AI Pipeline Execution Engine

This document details the architecture, data flow, components, and extension protocols for the generic AI Execution Engine located under `src/ai/`.

---

## 1. Engine Execution Flow

The `AIEngine` orchestrates decoupled modules to compile strings, complete calls, parse formats, validate models, and trigger retries:

```
[Prompt Template] + [Render Variables]
                  │
                  ▼
         ┌─────────────────┐
         │ PromptRenderer  │  <-- Interpolates variable values into template
         └─────────────────┘
                  │
                  ▼ [Rendered Text]
         ┌─────────────────┐
         │  RetryStrategy  │  <-- Loops client execution up to retry thresholds
         └─────────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │   AIProvider    │  <-- Requests LLM completions
         └─────────────────┘
                  │
                  ▼ [Raw Response String]
         ┌─────────────────┐
         │ ResponseParser  │  <-- Strips markdown blocks and decodes JSON
         └─────────────────┘
                  │
                  ▼ [Parsed Primitives]
         ┌─────────────────┐
         │ResponseValidator│  <-- Maps schema properties matching Pydantic class
         └─────────────────┘
                  │
                  ▼
        [Validated Story Model]
```

---

## 2. Platform Core Components

* **`exceptions.py`**: Declares isolated exceptions hierarchy (`AIPipelineError` -> `AIProviderError`, `PromptError`, `ValidationError`, `ParsingError`, `RetryExceededError`).
* **`prompt_loader.py`**: Loads prompt template files from the standard `prompts/` directory using `pathlib`, supporting name matching across multiple formats (`.md`, `.txt`).
* **`prompt_renderer.py`**: Replaces variables wrapped inside double braces (`{{variable}}`) within prompt files.
* **`response_parser.py`**: Converts raw string outputs into python datasets. Features `JSONResponseParser` that cleanly removes surrounding markdown wrappers (` ```json ... ``` `).
* **`validator.py`**: Validates structural outputs against targeted Pydantic `BaseModel` classes.
* **`retry.py`**: Implements retry strategies with custom limits, timeouts, and sleep intervals.
* **`engine.py`**: Dependency-injects providers and coordinates workflow steps.

---

## 3. Extending the Pipeline Engine

### Custom Output Parsers
To support parsing non-JSON responses (e.g. YAML, CSV, raw text blocks), extend the `ResponseParser` base class and pass the class instance into `AIEngine`'s constructor:
```python
from src.ai.response_parser import ResponseParser

class YAMLResponseParser(ResponseParser):
    def parse(self, text: str) -> dict:
        # custom yaml parsing logic
        pass
```

### Config Customizations
Configure timeouts and retry thresholds via settings in [config/settings.json](file:///D:/Video%20Automation/config/settings.json):
```json
"ai_engine": {
  "provider": "gemini",
  "model": "gemini-1.5-flash",
  "temperature": 0.1,
  "max_tokens": 4000,
  "timeout": 30.0,
  "retry_attempts": 5
}
```
