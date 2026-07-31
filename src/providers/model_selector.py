import logging
from typing import List, Tuple, Dict, Any, Optional
from config import CONFIG, ConfigurationError
from providers.model_registry import GeminiModelRegistry

logger = logging.getLogger(__name__)

class GeminiModelSelector:
    """Handles smart capability-aware Gemini model selection, filtering, and preferences."""

    def __init__(self, registry: Optional[GeminiModelRegistry] = None):
        self.registry = registry or GeminiModelRegistry()
        self._selection_reason: str = "No model selected yet."
        self._supported_methods: List[str] = []

    @property
    def selection_reason(self) -> str:
        return self._selection_reason

    @property
    def supported_methods(self) -> List[str]:
        return self._supported_methods

    def select_best_model(self, configured_model: str) -> str:
        """Selects the best available model based on configured name, preferences, and capabilities.

        Args:
            configured_model: Value of AI_MODEL settings (e.g. 'auto' or 'gemini-1.5-flash').

        Returns:
            str: Resolved model name.
        """
        # 1. Fetch raw models from registry
        client = self.registry._get_client()
        try:
            raw_models = list(client.models.list())
        except Exception as e:
            logger.warning(f"Failed to query model list dynamically: {e}. Falling back to default defaults.")
            raw_models = []

        # 2. Filter models based on actions and patterns
        filtered_models: List[Any] = []
        for model in raw_models:
            name = model.name or ""
            if name.startswith("models/"):
                name = name[len("models/"):]

            # A. Require generateContent action support
            actions = getattr(model, "supported_actions", []) or []
            if "generateContent" not in actions:
                continue

            # B. Exclude image-only, TTS-only, robotics, computer-use, veo, banana, lyria
            name_lower = name.lower()
            if any(k in name_lower for k in ("image", "tts", "robotics", "er-", "computer-use", "computer_use", "banana", "veo", "lyria")):
                continue

            # C. Exclude retired models (e.g., gemini-2.5-flash is retired by Google API for new users)
            if "gemini-2.5-flash" in name_lower or "retired" in name_lower or "deprecated" in name_lower:
                continue

            # D. Exclude preview models by default, unless requested
            if "preview" in name_lower and not (configured_model and "preview" in configured_model.lower()):
                continue

            filtered_models.append(model)

        # Extract filtered model names
        available_names = []
        for m in filtered_models:
            n = m.name or ""
            if n.startswith("models/"):
                n = n[len("models/"):]
            available_names.append(n)

        # If list is empty, default fallback defaults
        if not available_names:
            available_names = ["gemini-2.0-flash", "gemini-3.5-flash", "gemini-2.5-pro", "gemini-pro-latest"]
            self._supported_methods = ["generateContent"]
        else:
            # Store the actions of the first resolved model matching selection
            self._supported_methods = getattr(filtered_models[0], "supported_actions", []) or []

        # 3. Apply selection priority
        # Priority 1: Configured model (if not auto)
        if configured_model and configured_model.lower() != "auto":
            clean_config = configured_model
            if clean_config.startswith("models/"):
                clean_config = clean_config[len("models/"):]
            
            if clean_config in available_names:
                # Find matching model's actual supported actions
                for m in filtered_models:
                    n = m.name or ""
                    if n.startswith("models/"):
                        n = n[len("models/"):]
                    if n == clean_config:
                        self._supported_methods = getattr(m, "supported_actions", []) or []
                        break
                self._selection_reason = f"Configured model '{configured_model}' is available and fully supported."
                return clean_config
            else:
                # Configured model is unavailable. Attempt swap to fallback preferences.
                logger.warning(f"Configured model '{configured_model}' is not available/supported. Fallback to preference order.")

        # Priority 2: Preference Order
        preference_order = ["gemini-2.0-flash", "gemini-3.5-flash", "gemini-2.5-pro", "gemini-pro-latest"]
        for pref in preference_order:
            if pref in available_names:
                # Update supported actions to match selected model
                for m in filtered_models:
                    n = m.name or ""
                    if n.startswith("models/"):
                        n = n[len("models/"):]
                    if n == pref:
                        self._supported_methods = getattr(m, "supported_actions", []) or []
                        break
                self._selection_reason = (
                    f"Configured model '{configured_model}' fell back to highest preference stable text-generation model '{pref}'."
                    if configured_model.lower() == "auto"
                    else f"Configured model '{configured_model}' was unsupported; fell back to preference stable model '{pref}'."
                )
                return pref

        # Priority 3: First available model in filtered list
        selected = available_names[0]
        self._selection_reason = f"Selected first available compatible model '{selected}' from discovered registry."
        return selected
