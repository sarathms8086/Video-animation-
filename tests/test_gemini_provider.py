import pytest
from unittest.mock import MagicMock, patch
from pydantic import BaseModel
from pathlib import Path
import sys

# Ensure src/ is in the import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from config import ConfigurationError
from ai_provider import (
    GeminiProvider,
    GeminiProviderError,
    GeminiAPIKeyError,
    GeminiQuotaError,
    GeminiModelError,
    GeminiSafetyError,
    GeminiRateLimitError,
    GeminiTimeoutError
)
from google.genai.errors import APIError

class MockSchema(BaseModel):
    name: str
    count: int

@pytest.fixture
def mock_genai_client():
    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        yield mock_client

def test_gemini_provider_init_credentials_error():
    """Verifies that initializer fails fast on empty API keys."""
    with pytest.raises(ConfigurationError) as exc:
        GeminiProvider(api_key="   ")
    assert "Gemini API key not found" in str(exc.value)

def test_gemini_provider_generate_text_success(mock_genai_client):
    """Verifies successful text generation outputs and metadata extraction."""
    mock_response = MagicMock()
    mock_response.text = "Success Text Response"
    mock_response.usage_metadata = MagicMock()
    mock_response.usage_metadata.prompt_token_count = 12
    mock_response.usage_metadata.candidates_token_count = 8
    mock_response.usage_metadata.total_token_count = 20
    
    mock_genai_client.models.generate_content.return_value = mock_response

    provider = GeminiProvider(api_key="valid-key", model="gemini-1.5-flash")
    result = provider.generate_text("Generate a story", system_instruction="Be creative")

    assert result == "Success Text Response"
    mock_genai_client.models.generate_content.assert_called_once()
    
    # Check generated configuration
    called_config = mock_genai_client.models.generate_content.call_args[1]["config"]
    assert called_config.system_instruction == "Be creative"
    assert called_config.temperature == 0.7

def test_gemini_provider_generate_structured_output_success(mock_genai_client):
    """Verifies that response maps cleanly to Pydantic objects."""
    mock_response = MagicMock()
    mock_response.text = '{"name": "Squirrel", "count": 5}'
    mock_response.usage_metadata = MagicMock()
    mock_response.usage_metadata.prompt_token_count = 10
    mock_response.usage_metadata.candidates_token_count = 15
    mock_response.usage_metadata.total_token_count = 25

    mock_genai_client.models.generate_content.return_value = mock_response

    provider = GeminiProvider(api_key="valid-key", model="gemini-1.5-flash")
    result = provider.generate_structured_output("structured prompt", MockSchema)

    assert isinstance(result, MockSchema)
    assert result.name == "Squirrel"
    assert result.count == 5

    # Check generated config parameters
    called_config = mock_genai_client.models.generate_content.call_args[1]["config"]
    assert called_config.response_mime_type == "application/json"
    assert called_config.response_schema == MockSchema

def test_gemini_provider_invalid_api_key_mapping(mock_genai_client):
    """Verifies invalid API key error mapping."""
    mock_genai_client.models.generate_content.side_effect = APIError(
        code=400, response_json={"error": {"message": "API_KEY_INVALID"}}
    )
    provider = GeminiProvider(api_key="invalid-key")
    with pytest.raises(GeminiAPIKeyError) as exc:
        provider.generate_text("test prompt")
    assert "Gemini API key is invalid" in str(exc.value)

def test_gemini_provider_quota_exceeded_mapping(mock_genai_client):
    """Verifies quota limits reached error mapping."""
    mock_genai_client.models.generate_content.side_effect = APIError(
        code=429, response_json={"error": {"message": "Resource has exhausted quota limits"}}
    )
    provider = GeminiProvider(api_key="valid-key")
    with pytest.raises(GeminiQuotaError) as exc:
        provider.generate_text("test prompt")
    assert "Gemini quota exceeded" in str(exc.value)

def test_gemini_provider_unsupported_model_mapping(mock_genai_client):
    """Verifies model not supported error mapping."""
    mock_genai_client.models.generate_content.side_effect = APIError(
        code=404, response_json={"error": {"message": "models/gemini-invalid not found"}}
    )
    provider = GeminiProvider(api_key="valid-key")
    with pytest.raises(GeminiModelError) as exc:
        provider.generate_text("test prompt")
    assert "Gemini model unsupported" in str(exc.value)

def test_gemini_provider_safety_blocked_mapping(mock_genai_client):
    """Verifies content safety block error mapping."""
    mock_genai_client.models.generate_content.side_effect = Exception("Prompt blocked by safety filters.")
    provider = GeminiProvider(api_key="valid-key")
    with pytest.raises(GeminiSafetyError) as exc:
        provider.generate_text("test prompt")
    assert "Gemini request safety blocked" in str(exc.value)

def test_gemini_provider_timeout_mapping(mock_genai_client):
    """Verifies client timeout error mapping."""
    mock_genai_client.models.generate_content.side_effect = Exception("Connection timed out waiting for response.")
    provider = GeminiProvider(api_key="valid-key")
    with pytest.raises(GeminiTimeoutError) as exc:
        provider.generate_text("test prompt")
    assert "Gemini request timed out" in str(exc.value)

def test_gemini_provider_json_parsing_error(mock_genai_client):
    """Verifies response parsing exception wrap if content fails Pydantic validation."""
    mock_response = MagicMock()
    mock_response.text = '{"name": "Squirrel", "count": "not-an-int"}'
    mock_genai_client.models.generate_content.return_value = mock_response

    provider = GeminiProvider(api_key="valid-key")
    # Pydantic validation error should bubble up through map_gemini_error
    with pytest.raises(GeminiProviderError) as exc:
        provider.generate_structured_output("test", MockSchema)
    assert "Gemini provider execution failed" in str(exc.value)
