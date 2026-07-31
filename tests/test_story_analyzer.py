import pytest
from pathlib import Path
from unittest.mock import MagicMock
from pydantic import ValidationError

# Ensure src/ is in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from ai_provider import AIProvider
from models import Story, Character
from story_analyzer import (
    StoryAnalyzer,
    MissingTranscriptError,
    PromptNotFoundError,
    ProviderFailureError
)

# Standard mock Story response definition
SAMPLE_STORY = Story(
    title="Pip's Big Step",
    summary="A tiny squirrel learns to cross a bridge with a friend's help.",
    theme="Courage",
    moral="Courage grows one small step at a time.",
    target_age="3-6 years",
    setting="Forest stream",
    genre="Fable",
    tone="Encouraging",
    language="English",
    estimated_duration="4 minutes",
    characters=[
        Character(name="Pip", description="A small squirrel afraid of heights", visual_description="Fluffy red squirrel with big cute eyes"),
        Character(name="Daisy", description="A kind deer", visual_description="Gentle young deer with white spots")
    ],
    story_structure="Three-act",
    story_arc="Overcoming fear of crossing the bridge",
    main_conflict="Pip is too afraid to cross the creaky wooden bridge to go to the picnic.",
    resolution="Daisy deer coaches him to take one small step at a time, which gets him across.",
    learning_objectives=["Overcoming fear", "Supporting friends"]
)

@pytest.fixture
def mock_ai_provider():
    return MagicMock(spec=AIProvider)

@pytest.fixture
def story_analyzer(mock_ai_provider):
    return StoryAnalyzer(ai_provider=mock_ai_provider)

def test_analyze_success(story_analyzer, mock_ai_provider):
    """Verifies that a valid transcript successfully returns a structured Story object."""
    mock_ai_provider.generate_structured_output.return_value = SAMPLE_STORY

    transcript = "Hello, little friends. Today we are going to meet Pip..."
    result = story_analyzer.analyze(transcript)

    assert isinstance(result, Story)
    assert result.title == "Pip's Big Step"
    assert len(result.characters) == 2
    assert result.characters[0].name == "Pip"
    assert result.characters[1].name == "Daisy"
    mock_ai_provider.generate_structured_output.assert_called_once()

def test_analyze_empty_transcript(story_analyzer):
    """Verifies that passing empty or blank transcript strings raises MissingTranscriptError."""
    with pytest.raises(MissingTranscriptError):
        story_analyzer.analyze("")

    with pytest.raises(MissingTranscriptError):
        story_analyzer.analyze("   \n   ")

def test_analyze_prompt_not_found(mock_ai_provider):
    """Verifies that missing prompt file raises PromptNotFoundError."""
    analyzer = StoryAnalyzer(ai_provider=mock_ai_provider, prompt_path="non_existent_prompt_file.md")
    
    with pytest.raises(PromptNotFoundError):
        analyzer.analyze("Valid story text transcript.")

def test_analyze_validation_failure(story_analyzer, mock_ai_provider):
    """Verifies that Pydantic validation failures from LLM outputs raise ProviderFailureError."""
    # Raise Pydantic validation error using ValidationError.from_exception_data constructor
    mock_ai_provider.generate_structured_output.side_effect = ValidationError.from_exception_data(
        title="Story",
        line_errors=[{"type": "missing", "loc": ("title",), "input": {}}]
    )

    with pytest.raises(ProviderFailureError) as exc_info:
        story_analyzer.analyze("Valid story text transcript.")

    assert "validation" in str(exc_info.value).lower()

def test_analyze_provider_failure(story_analyzer, mock_ai_provider):
    """Verifies that general provider failures (timeouts, api errors) raise ProviderFailureError."""
    mock_ai_provider.generate_structured_output.side_effect = RuntimeError("API rate limit exceeded")

    with pytest.raises(ProviderFailureError) as exc_info:
        story_analyzer.analyze("Valid story text transcript.")

    assert "API provider error" or "rate limit" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
