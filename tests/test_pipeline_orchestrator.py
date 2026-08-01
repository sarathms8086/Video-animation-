import pytest
from unittest.mock import MagicMock
from pathlib import Path

# Ensure src/ and pipeline/ are in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
pipeline_dir = src_dir / "pipeline"
if str(pipeline_dir) not in sys.path:
    sys.path.append(str(pipeline_dir))

from models import Project, Asset, ProductionPackage
from pipeline import (
    PipelineStage,
    PipelineOrchestrator,
    PipelineStarted,
    StageStarted,
    StageCompleted,
    StageFailed,
    PipelineCompleted
)

@pytest.fixture
def mock_story_analyzer():
    mock = MagicMock()
    mock.ai_engine = MagicMock()
    mock.ai_engine.ai_provider = MagicMock()
    mock.ai_engine.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_engine.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def mock_character_generator():
    mock = MagicMock()
    mock.ai_engine = MagicMock()
    mock.ai_engine.ai_provider = MagicMock()
    mock.ai_engine.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_engine.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def mock_story_planner():
    mock = MagicMock()
    mock.ai_engine = MagicMock()
    mock.ai_engine.ai_provider = MagicMock()
    mock.ai_engine.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_engine.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def mock_scene_generator():
    mock = MagicMock()
    mock.ai_engine = MagicMock()
    mock.ai_engine.ai_provider = MagicMock()
    mock.ai_engine.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_engine.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def mock_visual_continuity_engine():
    mock = MagicMock()
    mock.ai_engine = MagicMock()
    mock.ai_engine.ai_provider = MagicMock()
    mock.ai_engine.ai_provider.__class__.__name__ = "MockProvider"
    mock.ai_engine.ai_provider.model = "mock-model"
    return mock

@pytest.fixture
def mock_package_builder():
    mock = MagicMock()
    mock_pkg = MagicMock(spec=ProductionPackage)
    mock.build.return_value = mock_pkg
    return mock

@pytest.fixture
def orchestrator(mock_story_analyzer,
                 mock_character_generator,
                 mock_story_planner,
                 mock_scene_generator,
                 mock_visual_continuity_engine,
                 mock_package_builder):
    return PipelineOrchestrator(
        story_analyzer=mock_story_analyzer,
        character_generator=mock_character_generator,
        story_planner=mock_story_planner,
        scene_generator=mock_scene_generator,
        visual_continuity_engine=mock_visual_continuity_engine,
        package_builder=mock_package_builder
    )

@pytest.fixture
def mock_project():
    assets = Asset(transcript="Pip squirrel transcript content.")
    return Project(id="proj_abc", assets=assets)

def test_pipeline_execution_success(orchestrator, mock_project, mock_package_builder):
    """Verifies complete chronological runs through all stages updates tracking metrics."""
    events = []
    orchestrator.register_listener(events.append)

    res = orchestrator.run(mock_project)

    # Check stage calls order
    orchestrator.story_analyzer.analyze.assert_called_once_with("Pip squirrel transcript content.")
    orchestrator.character_generator.generate.assert_called_once_with(mock_project, "Pip squirrel transcript content.")
    orchestrator.story_planner.plan.assert_called_once_with(mock_project, "Pip squirrel transcript content.")
    orchestrator.scene_generator.generate.assert_called_once_with(mock_project)
    orchestrator.visual_continuity_engine.generate_bible.assert_called_once_with(mock_project)
    mock_package_builder.build.assert_called_once_with(mock_project)

    # Check state updates
    assert mock_project.pipeline_state == PipelineStage.COMPLETED
    assert mock_project.last_completed_stage == PipelineStage.VISUAL_BIBLE_READY
    assert len(mock_project.execution_history) == 5

    # Check event broadcasts (1 pipeline start, 5 stages x 2 events, 1 pipeline complete = 12 events)
    assert len(events) == 12
    assert isinstance(events[0], PipelineStarted)
    assert isinstance(events[1], StageStarted)
    assert events[1].stage == PipelineStage.STORY_ANALYZED
    assert isinstance(events[2], StageCompleted)
    assert events[2].stage == PipelineStage.STORY_ANALYZED
    assert isinstance(events[-1], PipelineCompleted)
    
    # Verify we returned the production package
    assert res == mock_package_builder.build.return_value

def test_pipeline_execution_halt_on_failure(orchestrator, mock_project, mock_package_builder):
    """Verifies that an error in any stage halts downstream execution and logs failure event."""
    orchestrator.character_generator.generate.side_effect = RuntimeError("Extraction failed")
    events = []
    orchestrator.register_listener(events.append)

    with pytest.raises(RuntimeError) as exc:
        orchestrator.run(mock_project)

    assert "Extraction failed" in str(exc.value)

    # First stage succeeded, second stage failed
    orchestrator.story_analyzer.analyze.assert_called_once()
    orchestrator.character_generator.generate.assert_called_once()
    # Downstream should not be called
    orchestrator.story_planner.plan.assert_not_called()
    mock_package_builder.build.assert_not_called()

    # Verify states
    assert mock_project.pipeline_state == PipelineStage.FAILED
    assert mock_project.last_completed_stage == PipelineStage.STORY_ANALYZED
    assert len(mock_project.execution_history) == 1

    # Verify error events
    failure_event = events[-1]
    assert isinstance(failure_event, StageFailed)
    assert failure_event.stage == PipelineStage.CHARACTERS_READY
    assert "Extraction failed" in failure_event.error_message

def test_pipeline_resumability(orchestrator, mock_project, mock_package_builder):
    """Verifies that orchestrator resumes exactly after last completed stage."""
    mock_project.last_completed_stage = PipelineStage.STORY_PLANNED
    
    orchestrator.run(mock_project)

    # First three stages skipped
    orchestrator.story_analyzer.analyze.assert_not_called()
    orchestrator.character_generator.generate.assert_not_called()
    orchestrator.story_planner.plan.assert_not_called()

    # Remaining stages run
    orchestrator.scene_generator.generate.assert_called_once_with(mock_project)
    orchestrator.visual_continuity_engine.generate_bible.assert_called_once_with(mock_project)
    mock_package_builder.build.assert_called_once_with(mock_project)


def test_pipeline_orchestrator_ai_engine_injection_and_fallback(
    mock_story_analyzer,
    mock_character_generator,
    mock_story_planner,
    mock_scene_generator,
    mock_visual_continuity_engine,
    mock_package_builder
):
    """Verifies that PipelineOrchestrator handles injected ai_engine and correctly falls back to subcomponent engine."""
    from ai import AIEngine
    mock_engine_injected = MagicMock(spec=AIEngine)
    mock_engine_fallback = MagicMock(spec=AIEngine)
    
    # Initialize character_generator with a fallback engine
    mock_character_generator.ai_engine = mock_engine_fallback

    # 1. Verify fallback logic when no engine is injected
    orch_fallback = PipelineOrchestrator(
        story_analyzer=mock_story_analyzer,
        character_generator=mock_character_generator,
        story_planner=mock_story_planner,
        scene_generator=mock_scene_generator,
        visual_continuity_engine=mock_visual_continuity_engine,
        package_builder=mock_package_builder
    )
    assert orch_fallback.ai_engine == mock_engine_fallback

    # 2. Verify explicit injection overrides fallback
    orch_injected = PipelineOrchestrator(
        story_analyzer=mock_story_analyzer,
        character_generator=mock_character_generator,
        story_planner=mock_story_planner,
        scene_generator=mock_scene_generator,
        visual_continuity_engine=mock_visual_continuity_engine,
        package_builder=mock_package_builder,
        ai_engine=mock_engine_injected
    )
    assert orch_injected.ai_engine == mock_engine_injected

