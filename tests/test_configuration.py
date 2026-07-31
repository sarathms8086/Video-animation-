import pytest
from unittest.mock import patch
import os
from pathlib import Path

# Ensure src/ is in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from config import AppConfig, validate_config, load_config, ConfigurationError
from ai_provider import GeminiProvider, OpenAIProvider, AnthropicProvider

def test_config_initialization_success():
    """Verifies that config loads successfully and defaults exist."""
    config = load_config()
    assert isinstance(config, AppConfig)
    assert config.paths.data_dir == Path("data")

@patch.dict(os.environ, {
    "GEMINI_API_KEY": "gemini-test-secret",
    "AI_PROVIDER": "gemini",
    "AI_MODEL": "gemini-1.5-flash"
})
def test_dotenv_loads_and_maps_correctly():
    """Verifies that environment variables successfully override config fields."""
    config = load_config()
    assert config.api.gemini_api_key == "gemini-test-secret"
    assert config.ai_engine.provider == "gemini"
    assert config.ai_engine.model == "gemini-1.5-flash"

def test_validate_config_success():
    """Verifies validation passes for valid configurations."""
    config = AppConfig()
    config.ai_engine.provider = "gemini"
    config.api.gemini_api_key = "secret_gemini"
    config.ai_engine.model = "gemini-1.5-flash"
    
    # Should not raise ConfigurationError
    validate_config(config)

def test_missing_gemini_key_raises_exception():
    """Verifies that a missing Gemini API key raises a clear exception."""
    config = AppConfig()
    config.ai_engine.provider = "gemini"
    config.api.gemini_api_key = "" # Empty key
    
    with pytest.raises(ConfigurationError) as exc:
        validate_config(config)
    assert "Gemini API key not found" in str(exc.value)

def test_missing_openai_key_raises_exception():
    """Verifies that a missing OpenAI API key raises a clear exception."""
    config = AppConfig()
    config.ai_engine.provider = "openai"
    config.api.openai_api_key = "" # Empty key
    
    with pytest.raises(ConfigurationError) as exc:
        validate_config(config)
    assert "OpenAI API key not found" in str(exc.value)

def test_missing_anthropic_key_raises_exception():
    """Verifies that a missing Anthropic API key raises a clear exception."""
    config = AppConfig()
    config.ai_engine.provider = "anthropic"
    config.api.anthropic_api_key = "" # Empty key
    
    with pytest.raises(ConfigurationError) as exc:
        validate_config(config)
    assert "Anthropic API key not found" in str(exc.value)

def test_unsupported_provider_raises_exception():
    """Verifies that an unsupported provider name raises a clear validation error."""
    config = AppConfig()
    config.ai_engine.provider = "unsupported-provider"
    
    with pytest.raises(ConfigurationError) as exc:
        validate_config(config)
    assert "Unsupported AI provider" in str(exc.value)

def test_provider_constructors_raise_immediately():
    """Verifies that provider classes raise ConfigurationError immediately if initialized with missing credentials."""
    with pytest.raises(ConfigurationError) as exc_gemini:
        GeminiProvider(api_key="")
    assert "Gemini API key not found" in str(exc_gemini.value)

    with pytest.raises(ConfigurationError) as exc_openai:
        OpenAIProvider(api_key="")
    assert "OpenAI API key not found" in str(exc_openai.value)

    with pytest.raises(ConfigurationError) as exc_anthropic:
        AnthropicProvider(api_key="")
    assert "Anthropic API key not found" in str(exc_anthropic.value)
