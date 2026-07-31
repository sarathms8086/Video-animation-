import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock
from pydantic import BaseModel, Field

# Ensure src/ is in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
ai_dir = src_dir / "ai"
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from exceptions import (
    PromptError,
    AIProviderError,
    ValidationError,
    ParsingError,
    RetryExceededError
)
from response_parser import JSONResponseParser
from ai_provider import AIProvider
from engine import AIEngine

class MockModel(BaseModel):
    name: str = ""
    score: int = 100

@pytest.fixture
def mock_provider():
    return MagicMock(spec=AIProvider)

@pytest.fixture
def tmp_prompts_dir(tmp_path):
    # Create temporary prompt files
    md_file = tmp_path / "test_prompt.md"
    md_file.write_text("Hello {{name}}! Welcome to {{platform}}.", encoding="utf-8")
    
    txt_file = tmp_path / "simple_text.txt"
    txt_file.write_text("Simple static text.", encoding="utf-8")
    return tmp_path

@pytest.fixture
def ai_engine(mock_provider, tmp_prompts_dir):
    return AIEngine(
        ai_provider=mock_provider,
        prompts_dir=tmp_prompts_dir,
        retry_attempts=2,
        retry_backoff=0.01
    )

def test_prompt_loader_success(ai_engine):
    """Verifies prompt loader loads markdown and text templates successfully."""
    template = ai_engine.prompt_loader.load("test_prompt")
    assert "Hello {{name}}!" in template

    template_txt = ai_engine.prompt_loader.load("simple_text")
    assert template_txt == "Simple static text."

def test_prompt_loader_missing(ai_engine):
    """Verifies loader raises PromptError when file is missing."""
    with pytest.raises(PromptError):
        ai_engine.prompt_loader.load("non_existent_prompt")

def test_prompt_renderer_success(ai_engine):
    """Verifies that render replacements substitute variables correctly."""
    template = "Welcome {{user}} to {{app}}!"
    rendered = ai_engine.prompt_renderer.render(template, {"user": "Alice", "app": "Gemini Engine"})
    assert rendered == "Welcome Alice to Gemini Engine!"

def test_prompt_renderer_missing_variable(ai_engine):
    """Verifies renderer raises PromptError when a variable is missing."""
    template = "Welcome {{user}} to {{app}}!"
    with pytest.raises(PromptError):
        ai_engine.prompt_renderer.render(template, {"user": "Alice"})

def test_json_response_parser():
    """Verifies parser handles JSON strings and markdown wrapped blocks."""
    parser = JSONResponseParser()
    
    # Test valid JSON string
    assert parser.parse('{"name": "Alice", "score": 90}') == {"name": "Alice", "score": 90}
    
    # Test markdown code block wrapped JSON
    markdown_json = "```json\n{\"name\": \"Bob\", \"score\": 80}\n```"
    assert parser.parse(markdown_json) == {"name": "Bob", "score": 80}

    # Test malformed JSON raises ParsingError
    with pytest.raises(ParsingError):
        parser.parse('{"invalid_json": ')

def test_validator_success(ai_engine):
    """Verifies validator outputs parsed matching Pydantic class object."""
    data = {"name": "Alice", "score": 95}
    obj = ai_engine.validator.validate(data, MockModel)
    assert isinstance(obj, MockModel)
    assert obj.name == "Alice"
    assert obj.score == 95

def test_validator_failure(ai_engine):
    """Verifies validator raises ValidationError on bad types."""
    data = {"score": "not_an_integer"}
    with pytest.raises(ValidationError):
        ai_engine.validator.validate(data, MockModel)

def test_engine_execute_success(ai_engine, mock_provider):
    """Verifies end-to-end execution of pipeline succeeds."""
    mock_provider.generate_text.return_value = '```json\n{"name": "Pip", "score": 99}\n```'

    res = ai_engine.execute(
        prompt_name="test_prompt",
        variables={"name": "Pip", "platform": "Python"},
        response_model=MockModel
    )

    assert isinstance(res, MockModel)
    assert res.name == "Pip"
    assert res.score == 99
    mock_provider.generate_text.assert_called_once()

def test_engine_execute_provider_failure_retry(ai_engine, mock_provider):
    """Verifies retry strategy runs and recovers on successive successes."""
    mock_provider.generate_text.side_effect = [
        RuntimeError("Timeout error"),
        '{"name": "Succeed", "score": 100}'
    ]

    res = ai_engine.execute(
        prompt_name="test_prompt",
        variables={"name": "Pip", "platform": "Python"},
        response_model=MockModel
    )

    assert res.name == "Succeed"
    assert mock_provider.generate_text.call_count == 2

def test_engine_execute_retry_exceeded(ai_engine, mock_provider):
    """Verifies retry limits raise RetryExceededError upon consistent failures."""
    mock_provider.generate_text.side_effect = RuntimeError("Rate limit exceeded")

    with pytest.raises(RetryExceededError):
        ai_engine.execute(
            prompt_name="test_prompt",
            variables={"name": "Pip", "platform": "Python"},
            response_model=MockModel
        )
