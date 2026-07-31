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

from models import Project, Story, Character, StoryPlan, SceneOutline, Scene, SceneList
from ai import AIEngine
from scene_generator import SceneGenerator, SceneGeneratorError

@pytest.fixture
def mock_ai_engine():
    mock = MagicMock(spec=AIEngine)
    mock.ai_provider = MagicMock()
    mock.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def generator(mock_ai_engine):
    return SceneGenerator(ai_engine=mock_ai_engine)

@pytest.fixture
def mock_project():
    story = Story(title="The Brave Squirrel", summary="Pip crosses a bridge.")
    char = Character(id="c1", name="Pip", personality="Courageous")
    outline = SceneOutline(scene_number=1, title="Introduction", purpose="Establish Pip's fear")
    story_plan = StoryPlan(title="Storyboard", estimated_scene_count=1, scene_outline=[outline])
    return Project(id="p1", story=story, characters=[char], story_plan=story_plan)

def test_generate_scenes_success(generator, mock_ai_engine, mock_project):
    """Verifies that scene generator maps scenes successfully and updates Project.scenes."""
    mock_scene = Scene(
        id="scene_01",
        sequence_number=1,
        title="Introduction",
        summary="Pip arrives at the bridge.",
        duration=30,
        involved_characters=["Pip"],
        transition="fade"
    )
    mock_ai_engine.execute.return_value = SceneList(scenes=[mock_scene])

    result = generator.generate(mock_project)

    assert len(result) == 1
    assert result[0].title == "Introduction"
    assert result[0].transition == "fade"
    assert mock_project.scenes == result
    mock_ai_engine.execute.assert_called_once()

def test_generate_multiple_scenes(generator, mock_ai_engine, mock_project):
    """Verifies that multiple scenes are generated and saved correctly."""
    scene1 = Scene(id="scene_01", sequence_number=1, title="Start")
    scene2 = Scene(id="scene_02", sequence_number=2, title="Middle")
    mock_ai_engine.execute.return_value = SceneList(scenes=[scene1, scene2])

    result = generator.generate(mock_project)

    assert len(result) == 2
    assert result[0].title == "Start"
    assert result[1].title == "Middle"
    assert mock_project.scenes == result

def test_generate_missing_story(generator):
    """Verifies that missing story metadata raises SceneGeneratorError."""
    project = Project(id="p_empty")
    with pytest.raises(SceneGeneratorError):
        generator.generate(project)

def test_generate_missing_story_plan(generator):
    """Verifies that missing StoryPlan raises SceneGeneratorError."""
    story = Story(title="Squirrel")
    project = Project(id="p_no_plan", story=story)
    with pytest.raises(SceneGeneratorError):
        generator.generate(project)

def test_generate_validation_failure(generator, mock_ai_engine, mock_project):
    """Verifies that validation errors raise SceneGeneratorError."""
    mock_ai_engine.execute.side_effect = ValidationError.from_exception_data(
        title="SceneList",
        line_errors=[{"type": "missing", "loc": ("scenes",), "input": {}}]
    )

    with pytest.raises(SceneGeneratorError):
        generator.generate(mock_project)

def test_generate_parsing_error(generator, mock_ai_engine, mock_project):
    """Verifies general exceptions are wrapped as SceneGeneratorError."""
    mock_ai_engine.execute.side_effect = RuntimeError("Bad JSON from provider")

    with pytest.raises(SceneGeneratorError) as exc_info:
        generator.generate(mock_project)

    assert "Scene generation failed" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
