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

class MockModelInfo:
    def __init__(self, name: str, methods: list):
        self.name = name
        self.supported_actions = methods

@pytest.fixture
def mock_genai_client():
    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        yield mock_client

def test_model_discovery_success(mock_genai_client):
    """Verifies that model registry queries API and filters model names."""
    mock_genai_client.models.list.return_value = [
        MockModelInfo(name="models/gemini-1.5-flash", methods=["generateContent"]),
        MockModelInfo(name="models/gemini-1.5-pro", methods=["generateContent"]),
        MockModelInfo(name="models/unsupported-model", methods=["otherMethod"])
    ]
    
    registry = GeminiModelRegistry(api_key="secret-key")
    models = registry.list_models(force_refresh=True)

    assert len(models) == 2
    assert "gemini-1.5-flash" in models
    assert "gemini-1.5-pro" in models
    assert "unsupported-model" not in models

def test_is_supported_checks(mock_genai_client):
    """Verifies is_supported true/false returns."""
    mock_genai_client.models.list.return_value = [
        MockModelInfo(name="models/gemini-1.5-flash", methods=["generateContent"])
    ]
    registry = GeminiModelRegistry(api_key="secret-key")
    
    # Force loading cache
    registry.list_models(force_refresh=True)

    assert registry.is_supported("gemini-1.5-flash") is True
    assert registry.is_supported("models/gemini-1.5-flash") is True
    assert registry.is_supported("gemini-invalid") is False

def test_fallback_model_selection(mock_genai_client):
    """Verifies fallback choice if configured model is missing."""
    mock_genai_client.models.list.return_value = [
        MockModelInfo(name="models/gemini-1.5-pro", methods=["generateContent"])
    ]
    registry = GeminiModelRegistry(api_key="secret-key")
    
    # Configure in CONFIG
    with patch("config.CONFIG.ai_engine.model", "gemini-1.5-flash"):
        fallback = registry.get_default_model()
        # Since gemini-1.5-flash is missing, and gemini-1.5-flash fallback is missing, it falls back to first available: gemini-1.5-pro
        assert fallback == "gemini-1.5-pro"

def test_empty_list_fallback(mock_genai_client):
    """Verifies fallback list values if API returns empty list."""
    mock_genai_client.models.list.return_value = []
    
    registry = GeminiModelRegistry(api_key="secret-key")
    models = registry.list_models(force_refresh=True)

    # Standard fallback defaults
    assert len(models) == 2
    assert "gemini-1.5-flash" in models
    assert "gemini-1.5-pro" in models

def test_api_failure_handling(mock_genai_client):
    """Verifies that API failure propagates clean ConfigurationError."""
    mock_genai_client.models.list.side_effect = Exception("Network Connection Refused")
    
    registry = GeminiModelRegistry(api_key="secret-key")
    with pytest.raises(ConfigurationError) as exc:
        registry.list_models(force_refresh=True)
    assert "Failed to list Gemini models" in str(exc.value)
