# Resilient AI Execution Engine

The Resilient AI Execution Engine provides production-grade resilience to the Video Automation pipeline by automatically recovering from transient AI provider outages and rate-limiting blocks.

The rest of the pipeline remains completely unaware of retries and model failovers because the recovery logic is implemented transparently at the provider layer.

---

## Architecture

The workflow of an LLM request execution follows the layered hierarchy below:

```mermaid
graph TD
    Pipeline[Pipeline Orchestrator] --> Stage[Stage e.g., StoryAnalyzer]
    Stage --> AIProvider[ResilientAIProvider Wrapper]
    AIProvider --> ExecutionEngine[ExecutionEngine]
    ExecutionEngine --> RetryEngine[RetryEngine]
    RetryEngine --> ConcreteProvider[Concrete Provider e.g., GeminiProvider]
    ConcreteProvider --> Response[Response]
```

### Components

1. **`ResilientAIProvider`**: A transparent wrapper conforming to `AIProvider`. It proxies all calls (`generate_text`, `generate_structured_output`) to the `ExecutionEngine`. It overrides Python's `__class__` property to masquerade as the concrete provider class name for telemetry compatibility.
2. **`ExecutionEngine`**: Manages dynamic model failover. If all retries for the configured model fail, it fetches fallback models from the Model Registry and tries them sequentially.
3. **`RetryEngine`**: Evaluates transient errors, calculates exponential backoff delays with jitter, implements thread-safe telemetry metrics updates, and formats attempt logs.

---

## Retry Policy

Transient errors are retried according to a configurable backoff schedule:

- **Attempt 1**: Initial call. If it fails with a transient error, wait 2 seconds.
- **Attempt 2**: Retry. If it fails, wait 5 seconds.
- **Attempt 3**: Retry. If it fails, wait 10 seconds.
- **Attempt 4**: Final try with the active model. If it fails, initiate **Model Failover**.

### Transient vs. Non-Transient Failures

Only **transient failures** are retried:
- HTTP Status Codes: `429` (Too Many Requests), `500` (Internal Server Error), `502` (Bad Gateway), `503` (Service Unavailable), `504` (Gateway Timeout).
- Connection Timeouts.
- Network interruptions (connection resets, dns lookup failures, connection refused).

**Non-transient failures** propagate immediately:
- Invalid API Credentials / Key authentication errors.
- Invalid model parameters or unsupported models.
- Request safety block errors.
- Request/prompt structure validation errors.

---

## Failover Policy

If a model exhausts all its retry attempts:
1. `ExecutionEngine` queries the model registry to retrieve all available compatible models.
2. The initial failed model is excluded from the list.
3. The remaining models are sorted by stability preference:
   - `gemini-2.0-flash`
   - `gemini-3.5-flash`
   - `gemini-2.5-pro`
   - `gemini-pro-latest`
4. The provider is dynamically updated with the next fallback model.
5. The `RetryEngine` executes the attempt cycle again on the new model.
6. This cycle repeats until a fallback model succeeds, or all fallback models are exhausted.

---

## Configuration

Retry parameters are loaded dynamically from `config/settings.json`:

```json
{
  "retry": {
    "enabled": true,
    "max_attempts": 4,
    "backoff": [2, 5, 10, 20],
    "enable_jitter": true,
    "enable_model_failover": true
  }
}
```

### Options

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | `bool` | `true` | Enables or disables retry execution. |
| `max_attempts` | `int` | `4` | Number of attempts allowed per model. |
| `backoff` | `list[float]` | `[2.0, 5.0, 10.0, 20.0]` | Delays in seconds between consecutive attempts. |
| `enable_jitter` | `bool` | `true` | Applies random variation (+/- 20%) to backoffs to avoid synchronization. |
| `enable_model_failover` | `bool` | `true` | Enables switching to fallback models from the registry on persistent failures. |

---

## Logging Format

Every attempt logs structural information to the file/console logger:

### Success Attempt
```
2026-08-01 00:15:30 [INFO] RetryEngine: Attempt 1/4
Provider: GeminiProvider
Model: gemini-1.5-flash
Elapsed time: 1.45s
Final status: SUCCESS
```

### Retrying Attempt
```
2026-08-01 00:15:32 [WARNING] RetryEngine: Attempt 1/4 failed with transient error: API Error 503 Service Unavailable
2026-08-01 00:15:32 [INFO] RetryEngine: Attempt 1/4
Provider: GeminiProvider
Model: gemini-1.5-flash
Elapsed time: 0.12s
Retry delay: 2.15s
Reason: API Error 503 Service Unavailable
Retrying in 2.15 seconds...
```

### Model Switch Log
```
2026-08-01 00:15:34 [WARNING] ExecutionEngine: Model gemini-3.5-flash failed transiently on all attempts. Initiating intelligent model failover. Fallback list: ['gemini-2.0-flash', 'gemini-2.5-pro']
2026-08-01 00:15:34 [INFO] ExecutionEngine: Switching provider model from gemini-3.5-flash to fallback model gemini-2.0-flash...
```

---

## Metrics Collection

Metrics are aggregated dynamically during pipeline runs and saved to `pipeline_report.json` under the `"metrics"` key:

```json
{
  "execution_time": 42.12,
  "completed_stages": ["STORY_ANALYZED", "CHARACTERS_READY"],
  "failed_stages": [],
  "provider": "gemini",
  "model": "gemini-2.0-flash",
  "warnings": [],
  "errors": [],
  "metrics": {
    "total_retries": 2,
    "total_provider_switches": 1,
    "execution_time": 8.45,
    "final_provider": "GeminiProvider",
    "final_model": "gemini-2.0-flash",
    "average_retry_delay": 3.5
  }
}
```

---

## Troubleshooting

### High Failure Counts
If `total_provider_switches` is high or you receive `RetryExceededError`:
1. Check your network adapter/internet connection stability.
2. Check your API credentials in `.env` (expired keys or quota exhaustion).
3. Increase `max_attempts` or add longer backoff delays in `config/settings.json`.
