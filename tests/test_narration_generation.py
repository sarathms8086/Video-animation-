import pytest
import json
import wave
from pathlib import Path
import sys

# Ensure project directories are in import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
ai_dir = src_dir / "ai"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from models import (
    OptimizedPromptPackage, OptimizedPrompt, PromptFile, PromptType,
    ImageSettings, ProductionPackage, Project, Story, Scene, AudioPackage
)
from narration.generator import NarrationGenerationEngine
from narration.validator import NarrationGenerationValidator, AudioValidatorError


@pytest.fixture
def mock_context_data():
    # 1. Base Prompt Packages
    base_file = PromptFile(
        name="scene_001.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor illustration of Pip walking into woods."
    )
    opt_file = OptimizedPrompt(
        name="scene_001_optimized.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor illustration of Pip walking into woods. Golden hour lighting, Pixar 3D style.\n- **Negative Prompt**: blurry, text",
        original_name="scene_001.md"
    )
    opt_pkg = OptimizedPromptPackage(
        files=[base_file],
        optimized_files=[opt_file],
        negative_prompt="blurry, text",
        image_settings=ImageSettings(
            aspect_ratio="16:9",
            resolution="1920x1080",
            style="Pixar 3D style",
            quality="High"
        )
    )

    # 2. Production Package
    project = Project(id="test_narration_proj")
    project.story = Story(
        title="Fluffy Tail",
        summary="A story about Pip.",
        setting="Forest",
        tone="Inspirational",
        language="English",
        target_age="Kids"
    )
    
    s1 = Scene(
        id="s1",
        sequence_number=1,
        title="Pip climbs the tree",
        location="Sunny Pine Forest",
        narration="Pip climbed high up into the sunny pine forest canopy where he found a big pinecone.",
        involved_characters=["Pip"],
        camera="wide angle shot"
    )
    project.scenes = [s1]
    prod_pkg = ProductionPackage(project=project)

    return opt_pkg, prod_pkg


def test_narration_generation_engine_pcm_synthesis_flow(mock_context_data, tmp_path):
    """Verifies that the NarrationGenerationEngine synthesizes clean PCM WAV files and writes JSON metadata card files."""
    opt_pkg, prod_pkg = mock_context_data
    
    engine = NarrationGenerationEngine(output_dir=tmp_path)
    pkg = engine.generate(opt_pkg, prod_pkg)
    
    assert len(pkg.audio_assets) == 1
    assert len(pkg.metadata) == 1
    
    wav_file = tmp_path / "scene_001.wav"
    json_file = tmp_path / "scene_001.json"
    
    # Verify disk files
    assert wav_file.exists()
    assert json_file.exists()
    
    # Verify WAV header specs using standard wave library
    with wave.open(str(wav_file), "rb") as f:
        assert f.getframerate() == 24000
        assert f.getnchannels() == 1
        assert f.getsampwidth() == 2  # 16-bit
        duration = f.getnframes() / f.getframerate()
        assert duration > 0.0

    # Verify JSON metadata properties
    with json_file.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["provider"] == "GeminiTTSProvider"
    assert meta["sample_rate"] == 24000
    assert meta["language"] == "English"
    assert "scene_001.wav" in meta["output_path"]


def test_validator_raises_error_on_missing_files(tmp_path):
    """Verifies that validator raises exception if WAV or JSON files do not exist."""
    validator = NarrationGenerationValidator()
    
    wav_path = tmp_path / "scene_001.wav"
    json_path = tmp_path / "scene_001.json"
    
    with pytest.raises(AudioValidatorError) as exc:
        validator.validate(wav_path, json_path, 24000)
    assert "Generated WAV audio asset not found" in str(exc.value)


def test_validator_raises_error_on_sample_rate_mismatch(tmp_path):
    """Verifies that validator raises exception if actual WAV sample rate doesn't match expected."""
    validator = NarrationGenerationValidator()
    
    wav_path = tmp_path / "scene_001.wav"
    json_path = tmp_path / "scene_001.json"
    
    # Create an invalid WAV with 8000 Hz sample rate
    with wave.open(str(wav_path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(8000)
        f.writeframes(b"\x00" * 8000)
    
    # Create valid metadata JSON
    meta_data = {
        "provider": "Mock",
        "model": "Mock",
        "voice": "Female",
        "language": "English",
        "duration": 1.0,
        "sample_rate": 24000,
        "generation_time": 0.5,
        "timestamp": "2026-08-01T00:00:00Z",
        "output_path": str(wav_path)
    }
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(meta_data, f)
        
    with pytest.raises(AudioValidatorError) as exc:
        validator.validate(wav_path, json_path, 24000)
    assert "failed technical specs or playability checks" in str(exc.value)
