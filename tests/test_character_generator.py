import pytest
from unittest.mock import MagicMock
from pathlib import Path
from pydantic import ValidationError

# Ensure src/ and ai/ are in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
ai_dir = src_dir / "ai"
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from models import Project, Story, Character, CharacterList, Appearance
from ai import AIEngine
from character_extractor import CharacterBibleGenerator, CharacterGeneratorError

@pytest.fixture
def mock_ai_engine():
    mock = MagicMock(spec=AIEngine)
    # Mock nested provider properties for logging
    mock.ai_provider = MagicMock()
    mock.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def generator(mock_ai_engine):
    return CharacterBibleGenerator(ai_engine=mock_ai_engine)

@pytest.fixture
def mock_project():
    story = Story(title="Brave Squirrel", summary="Pip learns to be brave.")
    return Project(id="p1", story=story)

def test_generate_single_character_success(generator, mock_ai_engine, mock_project):
    """Verifies that extracting a single character profile updates project master registry."""
    char = Character(
        id="char_01",
        name="Pip",
        role="Protagonist",
        species="Squirrel",
        appearance=Appearance(fur_color="orange", height="short")
    )
    mock_ai_engine.execute.return_value = CharacterList(characters=[char])

    result = generator.generate(mock_project, "The story transcript content...")

    assert len(result) == 1
    assert result[0].name == "Pip"
    assert result[0].role == "Protagonist"
    assert mock_project.characters == result
    mock_ai_engine.execute.assert_called_once()

def test_generate_multiple_characters_success(generator, mock_ai_engine, mock_project):
    """Verifies that multiple characters are parsed and appended in index order."""
    char1 = Character(id="char_01", name="Pip")
    char2 = Character(id="char_02", name="Daisy")
    mock_ai_engine.execute.return_value = CharacterList(characters=[char1, char2])

    result = generator.generate(mock_project, "The story transcript content...")

    assert len(result) == 2
    assert result[0].name == "Pip"
    assert result[1].name == "Daisy"
    assert mock_project.characters == result

def test_generate_empty_transcript(generator, mock_project):
    """Verifies that empty transcript strings raise CharacterGeneratorError."""
    with pytest.raises(CharacterGeneratorError):
        generator.generate(mock_project, "")

    with pytest.raises(CharacterGeneratorError):
        generator.generate(mock_project, "   \n  ")

def test_generate_missing_story(generator):
    """Verifies that missing Project story metadata raises CharacterGeneratorError."""
    project = Project(id="p_empty")
    with pytest.raises(CharacterGeneratorError):
        generator.generate(project, "Transcript content")

def test_generate_validation_failure(generator, mock_ai_engine, mock_project):
    """Verifies that validation failures from AI completions raise CharacterGeneratorError."""
    mock_ai_engine.execute.side_effect = ValidationError.from_exception_data(
        title="CharacterList",
        line_errors=[{"type": "missing", "loc": ("characters",), "input": {}}]
    )

    with pytest.raises(CharacterGeneratorError):
        generator.generate(mock_project, "Transcript content")

def test_generate_parsing_error(generator, mock_ai_engine, mock_project):
    """Verifies that general parsing exceptions from completions raise CharacterGeneratorError."""
    mock_ai_engine.execute.side_effect = RuntimeError("Bad JSON encoding returned by provider")

    with pytest.raises(CharacterGeneratorError) as exc_info:
        generator.generate(mock_project, "Transcript content")

    assert "generation failed" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
