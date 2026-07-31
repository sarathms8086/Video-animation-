import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path

# Ensure src/ is in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from models import (
    Project, Story, CharacterList, Character, StoryPlan, SceneList, Scene,
    VisualBible, StyleGuide, AnimationStyle, ProductionPackage, Asset
)
from ai import AIEngine
from story_analyzer import StoryAnalyzer
from character_extractor import CharacterBibleGenerator
from story_planner import StoryPlanner
from scene_generator import SceneGenerator
from visual_continuity import VisualContinuityEngine
from production import ProductionPackageBuilder
from pipeline import PipelineOrchestrator, PipelineStage, StageFailed

@pytest.fixture
def mock_ai_engine():
    mock = MagicMock(spec=AIEngine)
    mock.ai_provider = MagicMock()
    mock.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_provider.model = "mock-model"

    def execute_side_effect(prompt_name, variables, response_model):
        if response_model == Story:
            return Story(title="Brave Squirrel", summary="A story of a brave squirrel.")
        elif response_model == CharacterList:
            return CharacterList(characters=[Character(id="c1", name="Pip", role="Protagonist", species="Squirrel")])
        elif response_model == StoryPlan:
            return StoryPlan(title="Brave Squirrel Outline", estimated_scene_count=1)
        elif response_model == SceneList:
            return SceneList(scenes=[Scene(id="s1", sequence_number=1, title="Scene 1", location="Woods")])
        elif response_model == VisualBible:
            return VisualBible(
                characters=[],
                environments=[],
                props=[],
                style_guide=StyleGuide(rendering_style="watercolor"),
                animation=AnimationStyle(frame_rate="24fps")
            )
        else:
            raise ValueError(f"Unknown response model in mock execute: {response_model}")

    mock.execute.side_effect = execute_side_effect
    return mock

@pytest.fixture
def orchestrator(mock_ai_engine):
    # Ingest the mock engine into actual component logic instances
    story_analyzer = StoryAnalyzer(ai_provider=mock_ai_engine.ai_provider)
    # Stub the analyze call to return Story since StoryAnalyzer was written for raw AIProvider
    story_analyzer.analyze = MagicMock(return_value=Story(title="Brave Squirrel", summary="A story of a brave squirrel."))
    
    char_gen = CharacterBibleGenerator(ai_engine=mock_ai_engine)
    planner = StoryPlanner(ai_engine=mock_ai_engine)
    scene_gen = SceneGenerator(ai_engine=mock_ai_engine)
    visual_continuity = VisualContinuityEngine(ai_engine=mock_ai_engine)
    package_builder = ProductionPackageBuilder()

    return PipelineOrchestrator(
        story_analyzer=story_analyzer,
        character_generator=char_gen,
        story_planner=planner,
        scene_generator=scene_gen,
        visual_continuity_engine=visual_continuity,
        package_builder=package_builder
    )

def test_pipeline_integration_success(orchestrator, mock_ai_engine):
    """Verifies that the end-to-end pipeline executes completely and produces a ProductionPackage."""
    project = Project(id="proj_integration")
    project.assets = Asset(transcript="This is a clean transcript about Pip the squirrel.")

    pkg = orchestrator.run(project)

    assert isinstance(pkg, ProductionPackage)
    assert pkg.metadata.project_id == "proj_integration"
    assert pkg.metadata.title == "Brave Squirrel"
    assert len(pkg.project.characters) == 1
    assert pkg.project.characters[0].name == "Pip"
    assert pkg.project.pipeline_state == "COMPLETED"
    assert pkg.project.last_completed_stage == "VISUAL_BIBLE_READY"

def test_pipeline_integration_missing_transcript(orchestrator):
    """Verifies that running without a transcript generates a warning/error where expected."""
    project = Project(id="proj_no_transcript")
    # Empty transcript will make story analyzer analyze run fail or return empty (mocked analyze handles empty check)
    orchestrator.story_analyzer.analyze.side_effect = ValueError("Transcript missing")

    with pytest.raises(ValueError):
        orchestrator.run(project)

    assert project.pipeline_state == "FAILED"

def test_pipeline_integration_module_failure(orchestrator, mock_ai_engine):
    """Verifies that a failure in a stage halts downstream execution and sets state to FAILED."""
    project = Project(id="proj_failed")
    project.assets = Asset(transcript="Valid transcript.")

    original_side_effect = mock_ai_engine.execute.side_effect

    def execute_fail_scenes(prompt_name, variables, response_model):
        if response_model == SceneList:
            raise ValueError("Generation failed")
        return original_side_effect(prompt_name, variables, response_model)

    mock_ai_engine.execute.side_effect = execute_fail_scenes

    from scene_generator import SceneGeneratorError
    with pytest.raises(SceneGeneratorError):
        orchestrator.run(project)

    assert project.pipeline_state == "FAILED"
    # Story analyzer, character bible generator, and story planner should have run (last_completed_stage = STORY_PLANNED)
    assert project.last_completed_stage == "STORY_PLANNED"
