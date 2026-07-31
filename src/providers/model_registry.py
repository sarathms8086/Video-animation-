import logging
from typing import List, Optional
from google import genai
from config import CONFIG, ConfigurationError

logger = logging.getLogger(__name__)

class GeminiModelRegistry:
    """Registry class responsible for dynamic Gemini model discovery and validation."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or CONFIG.api.gemini_api_key
        self._cached_models: Optional[List[str]] = None

    def _get_client(self) -> genai.Client:
        if not self.api_key or not self.api_key.strip():
            raise ConfigurationError(
                "Gemini API key not found. Please configure GEMINI_API_KEY in your .env file."
            )
        try:
            return genai.Client(api_key=self.api_key)
        except Exception as e:
            raise ConfigurationError(f"Failed to initialize Gemini client for model registry: {e}")

    def list_models(self, force_refresh: bool = False) -> List[str]:
        """Retrieves names of all available Gemini models that support generateContent.

        Args:
            force_refresh: If True, bypasses cache and queries API.

        Returns:
            List[str]: List of model names (e.g. ['gemini-1.5-flash', 'gemini-1.5-pro']).
        """
        if self._cached_models is not None and not force_refresh:
            return self._cached_models

        client = self._get_client()
        try:
            models_list = []
            for model in client.models.list():
                name = model.name or ""
                # Standardize model names by stripping "models/" prefix
                if name.startswith("models/"):
                    name = name[len("models/"):]
                
                # Check if it supports generation
                actions = model.supported_actions or []
                if "generateContent" in actions and name not in models_list:
                    models_list.append(name)
            
            if not models_list:
                # Fallback list if API succeeds but returns empty
                models_list = ["gemini-1.5-flash", "gemini-1.5-pro"]

            self._cached_models = models_list
            logger.info(f"Discovered {len(self._cached_models)} available Gemini models.")
            return self._cached_models
        except Exception as e:
            logger.error(f"Gemini model discovery API call failed: {e}")
            raise ConfigurationError(f"Failed to list Gemini models: {e}") from e

    def is_supported(self, model_name: str) -> bool:
        """Checks whether a given model is supported by the current API credentials."""
        if not model_name:
            return False
        
        # Strip models/ prefix if supplied
        if model_name.startswith("models/"):
            model_name = model_name[len("models/"):]

        from providers.model_selector import GeminiModelSelector
        selector = GeminiModelSelector(self)
        try:
            resolved = selector.select_best_model(model_name)
            return resolved == model_name
        except Exception:
            # If list API fails, fallback to checking standard defaults to prevent blockage
            fallback_defaults = ("gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash", "gemini-3.5-flash", "gemini-2.5-pro")
            return model_name in fallback_defaults

    def get_default_model(self) -> str:
        """Returns the configured model if supported, otherwise a suitable default fallback."""
        configured = CONFIG.ai_engine.model
        if configured.startswith("models/"):
            configured = configured[len("models/"):]

        from providers.model_selector import GeminiModelSelector
        selector = GeminiModelSelector(self)
        try:
            return selector.select_best_model(configured)
        except Exception:
            pass
            
        return "gemini-2.0-flash"
