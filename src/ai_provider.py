import json
import logging
import time
import sys
from abc import ABC, abstractmethod
from typing import Any, Dict, Type, List
from pathlib import Path
from pydantic import BaseModel
import openai
import anthropic
from google import genai
from google.genai import types
from google.genai.errors import APIError

# Add ai directory to sys.path to import exceptions without triggering ai package initialization
ai_dir = Path(__file__).resolve().parent / "ai"
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from exceptions import AIProviderError
from config import CONFIG, ConfigurationError

logger = logging.getLogger(__name__)

class GeminiProviderError(AIProviderError):
    """Base exception for all Gemini provider specific failures."""
    pass

class GeminiAPIKeyError(ConfigurationError):
    """Raised when Gemini API key is missing or invalid."""
    pass

class GeminiQuotaError(GeminiProviderError):
    """Raised when Gemini quota limits are exceeded."""
    pass

class GeminiModelError(GeminiProviderError):
    """Raised when model is unsupported or not found."""
    pass

class GeminiSafetyError(GeminiProviderError):
    """Raised when request or response is safety blocked."""
    pass

class GeminiRateLimitError(GeminiProviderError):
    """Raised when rate limits are exceeded."""
    pass

class GeminiTimeoutError(GeminiProviderError):
    """Raised when the request times out."""
    pass

def map_gemini_error(e: Exception) -> Exception:
    """Maps a Google SDK exception or APIError to a provider-specific exception."""
    err_str = str(e).lower()
    
    if "api key" in err_str or "api_key" in err_str or "api-key" in err_str or "key not found" in err_str or "invalid api key" in err_str or "key is not valid" in err_str:
        return GeminiAPIKeyError(f"Gemini API key is invalid or not authorized: {e}")
        
    if "503" in err_str or "unavailable" in err_str or "high demand" in err_str or "overloaded" in err_str or "temporary" in err_str:
        return GeminiProviderError(f"Gemini service unavailable: {e}")

    if "quota" in err_str or "limit exceeded" in err_str or "429" in err_str:
        if "rate limit" in err_str:
            return GeminiRateLimitError(f"Gemini rate limit exceeded: {e}")
        return GeminiQuotaError(f"Gemini quota exceeded: {e}")
        
    if "model" in err_str or "not found" in err_str or "404" in err_str or "not supported" in err_str:
        return GeminiModelError(f"Gemini model unsupported or not found: {e}")
        
    if "safety" in err_str or "block" in err_str:
        return GeminiSafetyError(f"Gemini request safety blocked: {e}")
        
    if "timeout" in err_str or "time out" in err_str or "timed out" in err_str:
        return GeminiTimeoutError(f"Gemini request timed out: {e}")
        
    return GeminiProviderError(f"Gemini provider execution failed: {e}")

class AIProvider(ABC):
    """Abstract interface defining required capabilities for AI model providers."""

    @abstractmethod
    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """Generates raw text response for a given prompt."""
        pass

    @abstractmethod
    def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_instruction: str | None = None,
        temperature: float = 0.1,
        **kwargs: Any
    ) -> BaseModel:
        """Generates structured data mapped to a Pydantic model."""
        pass

class OpenAIProvider(AIProvider):
    """Concrete AIProvider using the OpenAI client SDK."""

    def __init__(self, api_key: str, model: str | None = None):
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "OpenAI API key not found. Please configure OPENAI_API_KEY in your .env file."
            )
        resolved_model = model or CONFIG.ai_engine.model
        if not resolved_model or not resolved_model.strip():
            raise ConfigurationError("OpenAI model name must be provided.")
        self.api_key = api_key
        self.model = resolved_model
        self._client = openai.OpenAI(api_key=api_key)

    def _get_client(self) -> openai.OpenAI:
        return self._client

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        client = self._get_client()
        messages: List[Dict[str, str]] = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            **kwargs
        )
        return response.choices[0].message.content or ""

    def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_instruction: str | None = None,
        temperature: float = 0.1,
        **kwargs: Any
    ) -> BaseModel:
        client = self._get_client()
        messages: List[Dict[str, str]] = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        response = client.beta.chat.completions.parse(
            model=self.model,
            messages=messages,
            response_format=response_model,
            temperature=temperature,
            **kwargs
        )
        parsed = response.choices[0].message.parsed
        if parsed is None:
            raise ValueError("OpenAI failed to parse the structured output.")
        return parsed

class AnthropicProvider(AIProvider):
    """Concrete AIProvider using the Anthropic client SDK."""

    def __init__(self, api_key: str, model: str | None = None):
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "Anthropic API key not found. Please configure ANTHROPIC_API_KEY in your .env file."
            )
        resolved_model = model or CONFIG.ai_engine.model
        if not resolved_model or not resolved_model.strip():
            raise ConfigurationError("Anthropic model name must be provided.")
        self.api_key = api_key
        self.model = resolved_model
        self._client = anthropic.Anthropic(api_key=api_key)

    def _get_client(self) -> anthropic.Anthropic:
        return self._client

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        client = self._get_client()
        messages = [{"role": "user", "content": prompt}]
        response = client.messages.create(
            model=self.model,
            max_tokens=4000,
            system=system_instruction or "",
            messages=messages,
            temperature=temperature,
            **kwargs
        )
        return response.content[0].text if response.content else ""

    def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_instruction: str | None = None,
        temperature: float = 0.1,
        **kwargs: Any
    ) -> BaseModel:
        client = self._get_client()
        messages = [{"role": "user", "content": prompt}]
        schema = response_model.model_json_schema()
        
        tool = {
            "name": response_model.__name__,
            "description": f"Generates a structured {response_model.__name__} object.",
            "input_schema": schema
        }

        response = client.messages.create(
            model=self.model,
            max_tokens=4000,
            system=system_instruction or "",
            messages=messages,
            tools=[tool],
            tool_choice={"type": "tool", "name": response_model.__name__},
            temperature=temperature,
            **kwargs
        )

        tool_blocks = [b for b in response.content if b.type == "tool_use"]
        if not tool_blocks:
            raise ValueError("Anthropic did not return the expected tool call for structured output.")
        
        tool_use = tool_blocks[0]
        return response_model.model_validate(tool_use.input)

class GeminiProvider(AIProvider):
    """Concrete AIProvider using official Google GenAI client SDK."""

    def __init__(self, api_key: str, model: str | None = None):
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "Gemini API key not found. Please configure GEMINI_API_KEY in your .env file."
            )
        resolved_model = model
        if not resolved_model:
            try:
                from providers.model_registry import GeminiModelRegistry
                resolved_model = GeminiModelRegistry(api_key=api_key).get_default_model()
            except Exception:
                resolved_model = CONFIG.ai_engine.model
        if not resolved_model or not resolved_model.strip():
            raise ConfigurationError("Gemini model name must be provided.")
        self.api_key = api_key
        self.model = resolved_model
        try:
            self._client = genai.Client(api_key=api_key)
        except Exception as e:
            raise ConfigurationError(f"Failed to initialize Gemini Client: {e}")

    def _get_client(self) -> genai.Client:
        return self._client

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        client = self._get_client()
        start_time = time.time()
        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                **kwargs
            )
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config
            )
            latency = time.time() - start_time
            tokens_used = None
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                tokens_used = {
                    "prompt_tokens": response.usage_metadata.prompt_token_count,
                    "completion_tokens": response.usage_metadata.candidates_token_count,
                    "total_tokens": response.usage_metadata.total_token_count
                }
            logger.info(
                f"Gemini response generated successfully. Latency: {latency:.2f}s, Model: {self.model}, "
                f"Token Usage: {tokens_used}"
            )
            return response.text or ""
        except Exception as e:
            raise map_gemini_error(e) from e

    def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_instruction: str | None = None,
        temperature: float = 0.1,
        **kwargs: Any
    ) -> BaseModel:
        client = self._get_client()
        start_time = time.time()
        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=response_model,
                **kwargs
            )
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config
            )
            latency = time.time() - start_time
            content = response.text
            if not content:
                raise ValueError("Gemini returned empty response text for structured output.")

            parsed = response_model.model_validate_json(content)
            tokens_used = None
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                tokens_used = {
                    "prompt_tokens": response.usage_metadata.prompt_token_count,
                    "completion_tokens": response.usage_metadata.candidates_token_count,
                    "total_tokens": response.usage_metadata.total_token_count
                }
            logger.info(
                f"Gemini structured response generated. Latency: {latency:.2f}s, Model: {self.model}, "
                f"Token Usage: {tokens_used}"
            )
            return parsed
        except Exception as e:
            raise map_gemini_error(e) from e

class ResilientAIProvider(AIProvider):
    """Transparent proxy wrapper for AIProvider that delegates actions to ExecutionEngine."""

    def __init__(self, provider: AIProvider, execution_engine: Any):
        self.provider = provider
        self.execution_engine = execution_engine

    @property
    def model(self) -> str:
        return self.provider.model

    @model.setter
    def model(self, val: str):
        self.provider.model = val

    @property
    def __class__(self):
        # Dynamically masquerade as the underlying concrete provider class name
        return self.provider.__class__

    def __getattr__(self, name: str) -> Any:
        return getattr(self.provider, name)

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        return self.execution_engine.execute(
            self.provider,
            "generate_text",
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=temperature,
            **kwargs
        )

    def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_instruction: str | None = None,
        temperature: float = 0.1,
        **kwargs: Any
    ) -> BaseModel:
        return self.execution_engine.execute(
            self.provider,
            "generate_structured_output",
            prompt=prompt,
            response_model=response_model,
            system_instruction=system_instruction,
            temperature=temperature,
            **kwargs
        )

def get_provider(provider_name: str | None = None) -> AIProvider:
    """Factory loading concrete client provider dynamically with model injection.

    Args:
        provider_name: Custom provider string (openai, claude, gemini).

    Returns:
        AIProvider: Configured concrete implementation class instance wrapped in ResilientAIProvider.
    """
    if provider_name is None:
        provider_name = CONFIG.ai_engine.provider

    provider_name = provider_name.lower()
    
    # Access model resolution parameter
    model_name = CONFIG.ai_engine.model

    if provider_name == "openai":
        raw = OpenAIProvider(
            api_key=CONFIG.api.openai_api_key,
            model=model_name
        )
    elif provider_name in ("claude", "anthropic"):
        raw = AnthropicProvider(
            api_key=CONFIG.api.anthropic_api_key,
            model=model_name
        )
    elif provider_name == "gemini":
        # Resolve Gemini model dynamically using registry
        from providers.model_registry import GeminiModelRegistry
        registry = GeminiModelRegistry()
        resolved_model = registry.get_default_model()
        raw = GeminiProvider(
            api_key=CONFIG.api.gemini_api_key,
            model=resolved_model
        )
    else:
        raise ConfigurationError(f"Unsupported AI provider: {provider_name}")

    # Inject ExecutionEngine dynamic wrapper for pipeline error resilience
    from ai.engine import ExecutionEngine
    return ResilientAIProvider(raw, ExecutionEngine())
