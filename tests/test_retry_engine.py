import pytest
import time
import socket
from unittest.mock import MagicMock, patch
from pathlib import Path
import sys

# Ensure src/ and src/ai/ are in the import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
ai_dir = src_dir / "ai"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from exceptions import RetryExceededError, ValidationError, PromptError
from ai_provider import GeminiAPIKeyError, GeminiModelError, GeminiSafetyError
from ai.retry import RetryEngine
from ai.metrics import METRICS


def test_retry_on_429_success():
    """Verifies that RetryEngine retries on 429 and succeeds when raw call eventually returns."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=3, backoff_schedule=[0.01, 0.02], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        if len(calls) < 2:
            # Simulate a 429 APIError or generic exception with 429 in string
            raise RuntimeError("API Error: 429 Too Many Requests")
        return "Success"

    res = engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")
    assert res == "Success"
    assert len(calls) == 2
    assert METRICS.total_retries == 1
    assert len(METRICS.retry_delays) == 1
    assert METRICS.get_average_retry_delay() == pytest.approx(0.01)


def test_retry_on_500_503_success():
    """Verifies that RetryEngine retries on 500 and 503 errors."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=4, backoff_schedule=[0.01, 0.02, 0.03], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("Internal Server Error: 500")
        elif len(calls) == 2:
            raise RuntimeError("Service Unavailable: 503")
        return "Success"

    res = engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")
    assert res == "Success"
    assert len(calls) == 3
    assert METRICS.total_retries == 2


def test_retry_on_connection_timeout():
    """Verifies that RetryEngine retries on network/socket timeout and connection errors."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=3, backoff_schedule=[0.01, 0.01], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        if len(calls) < 3:
            raise socket.timeout("Connection timed out waiting for response.")
        return "Success"

    res = engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")
    assert res == "Success"
    assert len(calls) == 3
    assert METRICS.total_retries == 2


def test_no_retry_on_invalid_api_key():
    """Verifies that invalid API key errors propagate immediately without retry."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=3, backoff_schedule=[0.01, 0.01], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        raise GeminiAPIKeyError("Gemini API key is invalid or not authorized.")

    with pytest.raises(GeminiAPIKeyError):
        engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")

    assert len(calls) == 1
    assert METRICS.total_retries == 0


def test_no_retry_on_invalid_model():
    """Verifies that invalid model errors propagate immediately without retry."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=3, backoff_schedule=[0.01, 0.01], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        raise GeminiModelError("Gemini model unsupported or not found.")

    with pytest.raises(GeminiModelError):
        engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")

    assert len(calls) == 1
    assert METRICS.total_retries == 0


def test_retry_exhaustion_raises_retry_exceeded():
    """Verifies that reaching max attempts raises RetryExceededError."""
    METRICS.reset()
    engine = RetryEngine(max_attempts=3, backoff_schedule=[0.01, 0.01], enable_jitter=False)

    calls = []
    def dummy_func():
        calls.append(1)
        raise RuntimeError("Service Unavailable: 503")

    with pytest.raises(RetryExceededError) as exc:
        engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")

    assert len(calls) == 3
    assert METRICS.total_retries == 2
    assert "Maximum retry attempts (3) exceeded." in str(exc.value)


def test_exponential_backoff_calculation_with_jitter():
    """Verifies that exponential backoff schedule handles index exceeding and respects jitter settings."""
    METRICS.reset()
    # If we have 2 elements in backoff list but max_attempts=4, backoff should double
    # schedule: [0.01, 0.02], attempt 3 delay should be 0.02 * 2 = 0.04
    engine = RetryEngine(max_attempts=4, backoff_schedule=[0.01, 0.02], enable_jitter=True)

    calls = []
    def dummy_func():
        calls.append(1)
        raise RuntimeError("Service Unavailable: 503")

    with pytest.raises(RetryExceededError):
        engine.execute(dummy_func, "Gemini", "gemini-1.5-flash")

    assert len(calls) == 4
    assert len(METRICS.retry_delays) == 3
    # Check that jitter added random variation (delays should be within 80%-120% range)
    # Attempt 1 delay -> base 0.01
    assert 0.008 <= METRICS.retry_delays[0] <= 0.012
    # Attempt 2 delay -> base 0.02
    assert 0.016 <= METRICS.retry_delays[1] <= 0.024
    # Attempt 3 delay -> base 0.04 (exceeding backoff index, 0.02 * 2)
    assert 0.032 <= METRICS.retry_delays[2] <= 0.048
