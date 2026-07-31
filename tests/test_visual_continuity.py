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

from models import (
    Project, Story, Character, Scene, VisualBible,
    CharacterVisual, EnvironmentVisual, PropVisual, StyleGuide
)
from ai import AIEngine
from visual_continuity import VisualContinuityEngine, VisualContinuityError

@pytest.fixture
def mock_ai_engine():
    mock = MagicMock(spec=AIEngine)
    mock.ai_provider = MagicMock()
    mock.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def engine(mock_ai_engine):
    return VisualContinuityEngine(ai_engine=mock_ai_engine)

@pytest.fixture
def mock_project():
    story = Story(title="Brave Squirrel", summary="Pip crosses a bridge.")
    char = Character(id="c1", name="Pip", personality="Courageous")
    scene = Scene(id="s1", sequence_number=1, title="Introduction")
    return Project(id="p1", story=story, characters=[char], scenes=[scene])

def test_generate_bible_success(engine, mock_ai_engine, mock_project):
    """Verifies that visual continuity engine maps bibles successfully and updates Project.visual_bible."""
    mock_char_visual = CharacterVisual(
        character_id="c1",
        canonical_description="Small red squirrel.",
        clothing="blue vest"
    )
    mock_env_visual = EnvironmentVisual(
        id="env1",
        name="Oak Woods",
        description="Green foliage"
    )
    mock_prop_visual = PropVisual(
        id="prop1",
        name="Acorn Basket",
        description="Woven basket"
    )
    mock_style_guide = StyleGuide(
        animation_style="2D digital",
        rendering_style="watercolor"
    )
    mock_bible = VisualBible(
        characters=[mock_char_visual],
        environments=[mock_env_visual],
        props=[mock_prop_visual],
        style_guide=mock_style_guide
    )
    mock_ai_engine.execute.return_value = mock_bible

    result = engine.generate_bible(mock_project)

    assert isinstance(result, VisualBible)
    assert len(result.characters) == 1
    assert result.characters[0].character_id == "c1"
    assert result.environments[0].name == "Oak Woods"
    assert result.style_guide.rendering_style == "watercolor"
    assert mock_project.visual_bible == result
    mock_ai_engine.execute.assert_called_once()

def test_generate_bible_missing_story(engine):
    """Verifies that missing story metadata raises VisualContinuityError."""
    project = Project(id="p_empty")
    with pytest.raises(VisualContinuityError):
        engine.generate_bible(project)

def test_generate_bible_validation_failure(engine, mock_ai_engine, mock_project):
    """Verifies that validation errors raise VisualContinuityError."""
    mock_ai_engine.execute.side_effect = ValidationError.from_exception_data(
        title="VisualBible",
        line_errors=[{"type": "missing", "loc": ("characters",), "input": {}}]
    )

    with pytest.raises(VisualContinuityError):
        engine.generate_bible(mock_project)

def test_generate_bible_parsing_error(engine, mock_ai_engine, mock_project):
    """Verifies general exceptions are wrapped as VisualContinuityError."""
    mock_ai_engine.execute.side_effect = RuntimeError("Bad JSON from completions")

    with pytest.raises(VisualContinuityError) as exc_info:
        engine.generate_bible(mock_project)

    assert "Visual Bible generation failed" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
