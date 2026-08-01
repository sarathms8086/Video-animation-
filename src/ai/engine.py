import logging
import time
from pathlib import Path
from typing import Any, Dict, Type
from pydantic import BaseModel

from exceptions import AIProviderError
from prompt_loader import PromptLoader
from prompt_renderer import PromptRenderer
from response_parser import ResponseParser, JSONResponseParser
from validator import ResponseValidator
from retry import RetryStrategy

# Import AIProvider base class from main src package
import sys
# Make sure project parent packages are resolvable
sys.path.append(str(Path(__file__).resolve().parent.parent))
from ai_provider import AIProvider
from config import CONFIG

logger = logging.getLogger(__name__)

class AIEngine:
    """Central AI execution engine orchestrating loaders, renderers, provider clients, parsers, and schema validators."""

    def __init__(
        self,
        ai_provider: AIProvider,
        prompts_dir: Path | str | None = None,
        system_instruction: str | None = None,
        temperature: float = 0.1,
        retry_attempts: int = 3,
        retry_backoff: float = 1.0,
        timeout: float | None = None,
        response_parser: ResponseParser | None = None
    ):
        """Initializes the AIEngine.

        Args:
            ai_provider: Concrete AIProvider client instance (e.g. OpenAIProvider, GeminiProvider).
            prompts_dir: Optional custom prompts directory Path. Defaults to root prompts/ folder.
            system_instruction: Guidelines/instructions for the system role.
            temperature: Generation temperature setting.
            retry_attempts: Max retry attempts on failure.
            retry_backoff: Initial retry backoff factor in seconds.
            timeout: Max allowed duration for all execution attempts combined.
            response_parser: Custom response parser. Defaults to JSONResponseParser.
        """
        self.ai_provider = ai_provider
        
        if prompts_dir is None:
            # Resolve prompts/ relative to src/ai/engine.py parent
            project_root = Path(__file__).resolve().parent.parent.parent
            self.prompts_dir = project_root / "prompts"
        else:
            self.prompts_dir = Path(prompts_dir)

        self.system_instruction = system_instruction
        self.temperature = temperature
        self.response_parser = response_parser or JSONResponseParser()
        
        self.prompt_loader = PromptLoader(self.prompts_dir)
        self.prompt_renderer = PromptRenderer()
        self.validator = ResponseValidator()
        self.retry_strategy = RetryStrategy(max_attempts=retry_attempts, backoff=retry_backoff, timeout=timeout)

    def execute(
        self,
        prompt_name: str,
        variables: Dict[str, Any],
        response_model: Type[BaseModel]
    ) -> BaseModel:
        """Executes the AI prompt completion pipeline to return a validated typed Pydantic model.

        Args:
            prompt_name: Template name in prompts/ directory to load.
            variables: Replacement placeholders mapping dictionary.
            response_model: Target Pydantic schema class.

        Returns:
            BaseModel: Instantiated and validated Pydantic model response.
        """
        # 1. Load prompt template
        template = self.prompt_loader.load(prompt_name)
        
        # 2. Render prompt text
        prompt_text = self.prompt_renderer.render(template, variables)

        provider_name = self.ai_provider.__class__.__name__
        model_name = getattr(self.ai_provider, "model", "unknown")
        
        logger.info(f"Engine starting execution pipeline. Provider: {provider_name}, Model: {model_name}")

        start_time = time.time()
        retry_count = 0

        def run_completion():
            nonlocal retry_count
            retry_count += 1
            try:
                # We request raw text response from provider
                return self.ai_provider.generate_text(
                    prompt=prompt_text,
                    system_instruction=self.system_instruction,
                    temperature=self.temperature
                )
            except Exception as e:
                # Wrap all provider-specific errors
                raise AIProviderError(f"Provider Completion Request Failed: {e}") from e

        # 3. Call model under retry logic
        try:
            raw_response = self.retry_strategy.execute(run_completion, exc_to_catch=AIProviderError)
        except Exception as e:
            # We subtract 1 since retry_count was incremented at the start of run_completion
            final_retry_attempts = max(0, retry_count - 1)
            duration = time.time() - start_time
            logger.error(
                f"AI Engine pipeline failed. Provider: {provider_name}, Model: {model_name}, "
                f"Duration: {duration:.2f}s, Retries: {final_retry_attempts}. Error: {e}"
            )
            raise e

        duration = time.time() - start_time
        final_retry_attempts = max(0, retry_count - 1)
        
        logger.info(
            f"AI Provider returned raw text. Provider: {provider_name}, Model: {model_name}, "
            f"Duration: {duration:.2f}s, Retries: {final_retry_attempts}"
        )

        # 4. Parse content (e.g. parse JSON structure from text)
        parsed_data = self.response_parser.parse(raw_response)

        # 5. Validate against Pydantic schema
        validated_object = self.validator.validate(parsed_data, response_model)

        logger.info("AI Engine pipeline completed successfully. Validated model returned.")
        return validated_object


class ExecutionEngine:
    """Handles high-level model failover, provider switching, and retry coordination."""

    def __init__(self):
        retry_config = getattr(CONFIG, "retry", None)
        self.enable_model_failover = getattr(retry_config, "enable_model_failover", True) if retry_config else True

    def execute(
        self,
        provider: AIProvider,
        method_name: str,
        *args: Any,
        **kwargs: Any
    ) -> Any:
        """Executes a provider method under retry policies and intelligent failovers.

        Args:
            provider: Concrete AIProvider instance.
            method_name: The raw provider method name to call (e.g. "generate_text").
            args, kwargs: Arguments passed to the provider method.
        """
        provider_name = provider.__class__.__name__
        initial_model = getattr(provider, "model", "unknown")

        from ai.metrics import METRICS
        from ai.retry import RetryEngine
        retry_engine = RetryEngine()

        # Build raw callable
        raw_func = getattr(provider, method_name)

        try:
            # First attempt with the configured model
            return retry_engine.execute(
                func=lambda: raw_func(*args, **kwargs),
                provider_name=provider_name,
                model_name=provider.model,
                exc_to_catch=Exception
            )
        except Exception as e:
            # Check if we should trigger failover based on transient error status
            from exceptions import RetryExceededError
            cause = e.__cause__ if isinstance(e, RetryExceededError) else e
            if not self.enable_model_failover or not retry_engine.is_transient_error(cause):
                raise e

            # Perform model failover if provider is Gemini (or MockProvider for tests)
            fallback_models = []
            if "gemini" in provider_name.lower() or provider_name == "MockProvider" or "mock" in provider_name.lower():
                try:
                    from providers.model_registry import GeminiModelRegistry
                    registry = GeminiModelRegistry(api_key=getattr(provider, "api_key", None))
                    raw_fallback_models = registry.list_models()
                    # Filter out retired or unsupported models
                    for m in raw_fallback_models:
                        m_lower = m.lower()
                        if any(kw in m_lower for kw in ("gemini-2.5-flash", "retired", "deprecated", "image", "tts", "robotics", "er-", "computer-use", "computer_use", "banana", "veo", "lyria")):
                            continue
                        fallback_models.append(m)
                except Exception as reg_err:
                    logger.warning(f"Failed to fetch models from registry for failover: {reg_err}")
                    # Local fallback defaults if registry query fails
                    fallback_models = ["gemini-2.0-flash", "gemini-3.5-flash", "gemini-2.5-pro", "gemini-pro-latest"]

            # Filter out the initial failed model name
            clean_initial_model = initial_model
            if clean_initial_model.startswith("models/"):
                clean_initial_model = clean_initial_model[len("models/"):]

            fallbacks = []
            for m in fallback_models:
                m_clean = m
                if m_clean.startswith("models/"):
                    m_clean = m_clean[len("models/"):]
                if m_clean != clean_initial_model:
                    fallbacks.append(m)

            # Sort fallbacks based on selector priority order to pick the best fallbacks first
            priority = ["gemini-2.0-flash", "gemini-3.5-flash", "gemini-2.5-pro", "gemini-pro-latest"]
            sorted_fallbacks = []
            for p in priority:
                if p in fallbacks:
                    sorted_fallbacks.append(p)
            for f in fallbacks:
                if f not in sorted_fallbacks:
                    sorted_fallbacks.append(f)

            if not sorted_fallbacks:
                logger.error("No fallback models available for failover.")
                raise e

            logger.warning(
                f"Model {initial_model} failed transiently on all attempts. "
                f"Initiating intelligent model failover. Fallback list: {sorted_fallbacks}"
            )

            last_err = e
            for fallback_model in sorted_fallbacks:
                logger.info(f"Switching provider model from {provider.model} to fallback model {fallback_model}...")
                provider.model = fallback_model
                METRICS.record_switch()

                try:
                    # Execute with the new fallback model
                    new_retry_engine = RetryEngine()
                    return new_retry_engine.execute(
                        func=lambda: raw_func(*args, **kwargs),
                        provider_name=provider_name,
                        model_name=provider.model,
                        exc_to_catch=Exception
                    )
                except Exception as switch_err:
                    cause = switch_err.__cause__ if isinstance(switch_err, RetryExceededError) else switch_err
                    if not new_retry_engine.is_transient_error(cause):
                        raise switch_err
                    last_err = switch_err
                    logger.warning(f"Fallback model {fallback_model} also failed. Trying next model...")

            logger.error("All model failovers exhausted. AI execution pipeline failed.")
            raise last_err
