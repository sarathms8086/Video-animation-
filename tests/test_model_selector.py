import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
import sys

# Ensure src/ is in the import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from config import ConfigurationError
from providers.model_registry import GeminiModelRegistry
from providers.model_selector import GeminiModelSelector

class MockModelInfo:
    def __init__(self, name: str, actions: list):
        self.name = name
        self.supported_actions = actions

@pytest.fixture
def mock_registry():
    registry = MagicMock(spec=GeminiModelRegistry)
    # Mock registry API client list
    mock_client = MagicMock()
    registry._get_client.return_value = mock_client
    yield registry

def test_auto_selection_preference_order(mock_registry):
    """Verifies auto selection priority matches preference list: 2.0-flash, 3.5-flash, etc."""
    mock_registry._get_client.return_value.models.list.return_value = [
        MockModelInfo(name="models/gemini-2.5-pro", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-3.5-flash", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-2.0-flash", actions=["generateContent"])
    ]
    
    selector = GeminiModelSelector(registry=mock_registry)
    resolved = selector.select_best_model("auto")
    
    # gemini-2.0-flash is first in preference order over gemini-3.5-flash and gemini-2.5-pro
    assert resolved == "gemini-2.0-flash"
    assert "fell back to highest preference stable text-generation model" in selector.selection_reason

def test_explicit_model_validation(mock_registry):
    """Verifies that an explicitly requested model is validated and returned directly."""
    mock_registry._get_client.return_value.models.list.return_value = [
        MockModelInfo(name="models/gemini-1.5-pro", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-2.0-flash", actions=["generateContent"])
    ]
    
    selector = GeminiModelSelector(registry=mock_registry)
    resolved = selector.select_best_model("gemini-1.5-pro")
    
    assert resolved == "gemini-1.5-pro"
    assert "is available and fully supported" in selector.selection_reason

def test_deprecated_model_filtration(mock_registry):
    """Verifies that retired/deprecated models (like gemini-2.5-flash) are filtered out."""
    mock_registry._get_client.return_value.models.list.return_value = [
        MockModelInfo(name="models/gemini-2.5-flash", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-2.0-flash", actions=["generateContent"])
    ]
    
    selector = GeminiModelSelector(registry=mock_registry)
    resolved = selector.select_best_model("gemini-2.5-flash")
    
    # gemini-2.5-flash is retired/filtered out, falls back to stable preference list: gemini-2.0-flash
    assert resolved == "gemini-2.0-flash"

def test_preview_model_exclusion_by_default(mock_registry):
    """Verifies that preview models are excluded unless explicitly requested."""
    mock_registry._get_client.return_value.models.list.return_value = [
        MockModelInfo(name="models/gemini-3.0-pro-preview", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-2.0-flash", actions=["generateContent"])
    ]
    
    selector = GeminiModelSelector(registry=mock_registry)
    
    # Auto selection excludes preview models by default
    resolved_auto = selector.select_best_model("auto")
    assert resolved_auto == "gemini-2.0-flash"

    # Explicit preview selection preserves it
    resolved_explicit = selector.select_best_model("gemini-3.0-pro-preview")
    assert resolved_explicit == "gemini-3.0-pro-preview"

def test_capability_filtering_excludes_non_text_models(mock_registry):
    """Verifies exclusion of image-only, tts, robotics, and computer use models."""
    mock_registry._get_client.return_value.models.list.return_value = [
        MockModelInfo(name="models/gemini-flash-image", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-pro-tts", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-robotics-er", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-computer-use", actions=["generateContent"]),
        MockModelInfo(name="models/gemini-pro-latest", actions=["generateContent"])
    ]
    
    selector = GeminiModelSelector(registry=mock_registry)
    resolved = selector.select_best_model("auto")
    
    # Only gemini-pro-latest passes capability filters
    assert resolved == "gemini-pro-latest"

def test_api_failure_fallback_logic(mock_registry):
    """Verifies fallback list routing when API list call raises error."""
    mock_registry._get_client.return_value.models.list.side_effect = Exception("API Server Outage")
    
    selector = GeminiModelSelector(registry=mock_registry)
    resolved = selector.select_best_model("auto")
    
    # Fallback default from preference order is selected
    assert resolved == "gemini-2.0-flash"
