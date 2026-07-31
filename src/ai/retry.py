import time
import logging
import random
import sys
from pathlib import Path
from typing import Any, Callable, Type, List, Dict

# Ensure src/ is in the import path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from exceptions import RetryExceededError, ValidationError, PromptError
from config import CONFIG

logger = logging.getLogger(__name__)

class RetryStrategy:
    """Implements retry strategy execution with backoff and timeouts."""

    def __init__(self, max_attempts: int = 3, backoff: float = 1.0, timeout: float | None = None):
        """Initializes the retry strategy.

        Args:
            max_attempts: Maximum attempts before raising RetryExceededError.
            backoff: Backoff sleep factor between failures in seconds.
            timeout: Maximum aggregate time limit in seconds allowed for all retries.
        """
        self.max_attempts = max_attempts
        self.backoff = backoff
        self.timeout = timeout

    def execute(self, func: Callable[[], Any], exc_to_catch: Type[Exception] | tuple[Type[Exception], ...] = Exception) -> Any:
        """Executes a function under the retry protocol.

        Args:
            func: The callable function to execute.
            exc_to_catch: Exception or tuple of exceptions that trigger a retry.
        """
        start_time = time.time()
        attempt = 0
        last_exception = None

        while attempt < self.max_attempts:
            attempt += 1
            
            # Check timeout condition
            if self.timeout is not None:
                elapsed = time.time() - start_time
                if elapsed >= self.timeout:
                    logger.error("Retry strategy timed out.")
                    raise RetryExceededError(
                        f"Retry timeout exceeded. Maximum duration: {self.timeout}s. Elapsed: {elapsed:.2f}s."
                    ) from last_exception

            try:
                logger.info(f"Execution attempt {attempt}/{self.max_attempts}...")
                return func()
            except exc_to_catch as e:
                logger.warning(f"Attempt {attempt}/{self.max_attempts} failed with error: {e}")
                last_exception = e
                
                if attempt < self.max_attempts:
                    # Implement linear backoff sleep
                    sleep_time = self.backoff * attempt
                    logger.info(f"Sleeping for {sleep_time}s before next retry...")
                    time.sleep(sleep_time)
            
        logger.error("Maximum retry attempts exceeded.")
        raise RetryExceededError(
            f"Maximum retry attempts ({self.max_attempts}) exceeded."
        ) from last_exception


class RetryEngine:
    """Handles transient error detection, exponential backoff with optional jitter, and execution retries."""

    def __init__(
        self,
        max_attempts: int | None = None,
        backoff_schedule: List[float] | None = None,
        enable_jitter: bool | None = None
    ):
        retry_config = getattr(CONFIG, "retry", None)
        self.enabled = getattr(retry_config, "enabled", True) if retry_config else True
        self.max_attempts = max_attempts if max_attempts is not None else (getattr(retry_config, "max_attempts", 4) if retry_config else 4)
        self.backoff_schedule = backoff_schedule if backoff_schedule is not None else (getattr(retry_config, "backoff", [2.0, 5.0, 10.0, 20.0]) if retry_config else [2.0, 5.0, 10.0, 20.0])
        self.enable_jitter = enable_jitter if enable_jitter is not None else (getattr(retry_config, "enable_jitter", True) if retry_config else True)

    def execute(
        self,
        func: Callable[[], Any],
        provider_name: str,
        model_name: str,
        exc_to_catch: Type[Exception] | tuple[Type[Exception], ...] = Exception
    ) -> Any:
        """Executes the callable under retry policy.

        Args:
            func: The callable to execute.
            provider_name: Name of the AI provider for logging.
            model_name: Name of the active AI model for logging.
            exc_to_catch: Exception types to catch.
        """
        from ai.metrics import METRICS
        if not self.enabled:
            return func()

        start_time = time.time()
        attempt = 0
        last_exception = None

        while attempt < self.max_attempts:
            attempt += 1
            attempt_start_time = time.time()

            try:
                result = func()
                elapsed = time.time() - start_time
                # Log success
                logger.info(
                    f"Attempt {attempt}/{self.max_attempts}\n"
                    f"Provider: {provider_name}\n"
                    f"Model: {model_name}\n"
                    f"Elapsed time: {elapsed:.2f}s\n"
                    f"Final status: SUCCESS"
                )
                METRICS.record_execution(elapsed, provider_name, model_name)
                return result
            except exc_to_catch as e:
                elapsed = time.time() - attempt_start_time
                last_exception = e

                # Classify the exception: is it transient?
                if not self.is_transient_error(e):
                    # Not a transient error, log and raise immediately without retrying
                    logger.error(
                        f"Non-transient error encountered during attempt {attempt}/{self.max_attempts}.\n"
                        f"Provider: {provider_name}\n"
                        f"Model: {model_name}\n"
                        f"Elapsed time: {time.time() - start_time:.2f}s\n"
                        f"Reason: {e}\n"
                        f"Final status: FAILED"
                    )
                    raise e

                # Log failure of this attempt
                logger.warning(
                    f"Attempt {attempt}/{self.max_attempts} failed with transient error: {e}"
                )

                if attempt < self.max_attempts:
                    # Calculate delay
                    if attempt - 1 < len(self.backoff_schedule):
                        delay = self.backoff_schedule[attempt - 1]
                    else:
                        delay = self.backoff_schedule[-1] * (2 ** (attempt - len(self.backoff_schedule)))

                    # Apply optional jitter
                    if self.enable_jitter:
                        # Add a jitter of +/- 10%
                        delay = delay * random.uniform(0.8, 1.2)

                    delay = max(0.0, delay)

                    # Log the retry details in the exact format requested
                    logger.info(
                        f"Attempt {attempt}/{self.max_attempts}\n"
                        f"Provider: {provider_name}\n"
                        f"Model: {model_name}\n"
                        f"Elapsed time: {time.time() - start_time:.2f}s\n"
                        f"Retry delay: {delay:.2f}s\n"
                        f"Reason: {e}\n"
                        f"Retrying in {delay:.2f} seconds..."
                    )

                    METRICS.record_retry(delay)
                    
                    time.sleep(delay)
                else:
                    # Log final status after all retries are exhausted
                    logger.error(
                        f"Attempt {attempt}/{self.max_attempts} failed (Max attempts exhausted).\n"
                        f"Provider: {provider_name}\n"
                        f"Model: {model_name}\n"
                        f"Elapsed time: {time.time() - start_time:.2f}s\n"
                        f"Reason: {e}\n"
                        f"Final status: EXHAUSTED"
                    )

        raise RetryExceededError(
            f"Maximum retry attempts ({self.max_attempts}) exceeded."
        ) from last_exception

    @staticmethod
    def is_transient_error(e: Exception) -> bool:
        err_str = str(e).lower()
        
        # Check standard exception class types
        from exceptions import ValidationError, PromptError
        from ai_provider import GeminiAPIKeyError, GeminiModelError, GeminiSafetyError
        
        if isinstance(e, (GeminiAPIKeyError, GeminiModelError, GeminiSafetyError, ValidationError, PromptError)):
            return False

        # Check status codes
        status_code = None
        if hasattr(e, "status_code"):
            status_code = getattr(e, "status_code")
        elif hasattr(e, "code"):
            status_code = getattr(e, "code")

        if status_code is not None:
            if status_code in (429, 500, 502, 503, 504):
                return True
            if status_code in (400, 401, 403, 404):
                return False

        # Check message content for status codes or keywords
        import re
        if re.search(r'\b(429|500|502|503|504)\b', err_str):
            return True
            
        if re.search(r'\b(400|401|403|404)\b', err_str):
            return False

        import socket
        if isinstance(e, (socket.timeout, TimeoutError, ConnectionError, OSError)):
            return True

        transient_keywords = [
            "timeout", "time out", "timed out", "connection", "connect",
            "network", "interruption", "reset", "refused", "unavailable",
            "quota", "rate limit", "429", "500", "502", "503", "504"
        ]
        if any(kw in err_str for kw in transient_keywords):
            non_retryable_keywords = [
                "api key", "api_key", "api-key", "invalid key", "unauthorized",
                "auth", "invalid model", "not found", "404", "invalid request",
                "validation", "safety", "blocked"
            ]
            if any(nr in err_str for nr in non_retryable_keywords):
                return False
            return True

        return False
