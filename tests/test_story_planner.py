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

from models import Project, Story, Character, StoryPlan, SceneOutline
from ai import AIEngine
from story_planner import StoryPlanner, StoryPlannerError

@pytest.fixture
def mock_ai_engine():
    mock = MagicMock(spec=AIEngine)
    mock.ai_provider = MagicMock()
    mock.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def planner(mock_ai_engine):
    return StoryPlanner(ai_engine=mock_ai_engine)

@pytest.fixture
def mock_project():
    story = Story(title="Little Squirrel", summary="Pip learns courage.")
    char = Character(id="c1", name="Pip", personality="Adventurous")
    return Project(id="p1", story=story, characters=[char])

def test_plan_success(planner, mock_ai_engine, mock_project):
    """Verifies that story planner maps plans successfully and updates Project.story_plan."""
    outline = SceneOutline(
        scene_number=1,
        title="The Creaky Bridge",
        purpose="Introduce the fear obstacle",
        summary="Pip arrives at the wooden bridge and is afraid.",
        estimated_duration=30,
        involved_characters=["Pip"],
        emotional_tone="anxious",
        transition_to_next="Fade to black"
    )
    mock_plan = StoryPlan(
        title="Pip's Courage",
        estimated_scene_count=1,
        estimated_duration=30,
        pacing="gentle",
        target_audience="3-5 years",
        narrative_structure="Three-act",
        production_notes="Soft light tones",
        scene_outline=[outline]
    )
    mock_ai_engine.execute.return_value = mock_plan

    result = planner.plan(mock_project, "Clean transcript text...")

    assert isinstance(result, StoryPlan)
    assert result.title == "Pip's Courage"
    assert len(result.scene_outline) == 1
    assert result.scene_outline[0].title == "The Creaky Bridge"
    assert mock_project.story_plan == result
    mock_ai_engine.execute.assert_called_once()

def test_plan_pacing_styles(planner, mock_ai_engine, mock_project):
    """Verifies that different pacing styles execute successfully."""
    for pacing in ["fast", "medium", "gentle"]:
        mock_plan = StoryPlan(pacing=pacing)
        mock_ai_engine.execute.return_value = mock_plan
        result = planner.plan(mock_project, "Transcript content...")
        assert result.pacing == pacing

def test_plan_empty_transcript(planner, mock_project):
    """Verifies empty transcript triggers StoryPlannerError."""
    with pytest.raises(StoryPlannerError):
        planner.plan(mock_project, "")

    with pytest.raises(StoryPlannerError):
        planner.plan(mock_project, "   ")

def test_plan_missing_story(planner):
    """Verifies missing story metadata triggers StoryPlannerError."""
    project = Project(id="p_empty")
    with pytest.raises(StoryPlannerError):
        planner.plan(project, "Transcript content...")

def test_plan_validation_failure(planner, mock_ai_engine, mock_project):
    """Verifies validation failures trigger StoryPlannerError."""
    mock_ai_engine.execute.side_effect = ValidationError.from_exception_data(
        title="StoryPlan",
        line_errors=[{"type": "missing", "loc": ("title",), "input": {}}]
    )

    with pytest.raises(StoryPlannerError):
        planner.plan(mock_project, "Transcript content...")

def test_plan_parsing_error(planner, mock_ai_engine, mock_project):
    """Verifies general exceptions are wrapped as StoryPlannerError."""
    mock_ai_engine.execute.side_effect = RuntimeError("Bad JSON from completions")

    with pytest.raises(StoryPlannerError) as exc_info:
        planner.plan(mock_project, "Transcript content...")

    assert "Story planning failed" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
