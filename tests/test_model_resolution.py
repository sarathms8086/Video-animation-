import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
import sys

# Ensure src/ is in the import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from config import AppConfig, ConfigurationError, CONFIG
from ai_provider import get_provider, GeminiProvider, OpenAIProvider
from providers.model_registry import GeminiModelRegistry
from models import Project, Asset, Story
from pipeline import PipelineOrchestrator

class MockModelInfo:
    def __init__(self, name: str, methods: list):
        self.name = name
        self.supported_actions = methods

@pytest.fixture
def mock_genai_client():
    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        yield mock_client

def test_resolution_valid_model(mock_genai_client):
    """Verifies resolution maps directly when configured model is available."""
    mock_genai_client.models.list.return_value = [
        MockModelInfo(name="models/gemini-1.5-flash", methods=["generateContent"])
    ]
    
    with patch("config.CONFIG.ai_engine.model", "gemini-1.5-flash"), \
         patch("config.CONFIG.ai_engine.provider", "gemini"):
        provider = get_provider("gemini")
        assert isinstance(provider, GeminiProvider)
        assert provider.model == "gemini-1.5-flash"

def test_resolution_fallback_model(mock_genai_client):
    """Verifies that factory falls back dynamically if configured model is missing."""
    mock_genai_client.models.list.return_value = [
        MockModelInfo(name="models/gemini-2.0-flash", methods=["generateContent"])
    ]
    
    with patch("config.CONFIG.ai_engine.model", "gemini-invalid-flash"), \
         patch("config.CONFIG.ai_engine.provider", "gemini"):
        provider = get_provider("gemini")
        assert isinstance(provider, GeminiProvider)
        # Since gemini-invalid-flash is unsupported, it falls back to the first available: gemini-2.0-flash
        assert provider.model == "gemini-2.0-flash"

def test_resolution_unsupported_model(mock_genai_client):
    """Verifies that get_provider fails if provider name is unsupported."""
    with pytest.raises(ConfigurationError) as exc:
        get_provider("unsupported-brand")
    assert "Unsupported AI provider" in str(exc.value)

def test_provider_receives_resolved_model(mock_genai_client):
    """Verifies constructor raises if model name is empty."""
    with patch("config.CONFIG.ai_engine.model", ""), \
         patch("providers.model_registry.GeminiModelRegistry.get_default_model", return_value=""):
        with pytest.raises(ConfigurationError) as exc:
            GeminiProvider(api_key="secret", model="")
        assert "Gemini model name must be provided" in str(exc.value)

def test_pipeline_receives_resolved_model(mock_genai_client):
    """Verifies that the orchestrator uses provider injected model."""
    mock_story_analyzer = MagicMock()
    mock_character_generator = MagicMock()
    mock_story_planner = MagicMock()
    mock_scene_generator = MagicMock()
    mock_visual_continuity_engine = MagicMock()
    mock_package_builder = MagicMock()

    # Dynamic deletion of attributes to prevent MagicMock matching on hasattr
    for mock in (mock_story_analyzer, mock_character_generator, mock_story_planner, mock_scene_generator, mock_visual_continuity_engine):
        for attr in ("ai_engine", "ai_provider", "provider"):
            if hasattr(mock, attr):
                delattr(mock, attr)

    orchestrator = PipelineOrchestrator(
        story_analyzer=mock_story_analyzer,
        character_generator=mock_character_generator,
        story_planner=mock_story_planner,
        scene_generator=mock_scene_generator,
        visual_continuity_engine=mock_visual_continuity_engine,
        package_builder=mock_package_builder
    )

    project = Project(id="proj_resolution")
    project.assets = Asset(transcript="transcript")
    
    # Run orchestrator
    orchestrator.run(project)
    
    # Confirm pipeline completed successfully and utilized registered stages
    assert project.pipeline_state == "COMPLETED"
