import pytest
import json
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
    ImageSettings, VideoPackage
)
from video_generation.generator import VideoGenerationEngine
from video_generation.validator import VideoGenerationValidator, VideoValidatorError


@pytest.fixture
def mock_optimized_package():
    # Base prompt file
    base_file = PromptFile(
        name="scene_001.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor illustration of Pip walking into woods."
    )
    # Optimized prompt file
    opt_file = OptimizedPrompt(
        name="scene_001_optimized.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor illustration of Pip walking into woods. Golden hour lighting, Pixar 3D style.\n- **Negative Prompt**: blurry, text",
        original_name="scene_001.md"
    )
    
    return OptimizedPromptPackage(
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


def test_video_generation_engine_fallback_flow(mock_optimized_package, tmp_path):
    """Verifies that the VideoGenerationEngine compiles scene MP4s using FFmpeg and writes JSON metadata."""
    images_dir = tmp_path / "images"
    videos_dir = tmp_path / "videos"
    images_dir.mkdir()
    videos_dir.mkdir()
    
    # 1. Create a dummy PNG image to serve as source image
    from PIL import Image
    img_path = images_dir / "scene_001.png"
    img = Image.new("RGB", (1920, 1080), color="green")
    img.save(img_path, format="PNG")
    
    # 2. Run engine
    engine = VideoGenerationEngine(
        output_dir=videos_dir,
        images_dir=images_dir
    )
    pkg = engine.generate(mock_optimized_package)
    
    assert len(pkg.videos) == 1
    assert len(pkg.metadata) == 1
    
    mp4_file = videos_dir / "scene_001.mp4"
    json_file = videos_dir / "scene_001.json"
    
    # Verify disk files
    assert mp4_file.exists()
    assert json_file.exists()
    
    # Verify JSON metadata properties
    with json_file.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["provider"] == "GeminiVideoProvider"
    assert meta["resolution"] == "1920x1080"
    assert meta["fps"] == 30
    assert meta["duration"] == 5.0
    assert "scene_001.mp4" in meta["output_path"]


def test_validator_raises_error_on_missing_files(tmp_path):
    """Verifies that validator raises exception if MP4 or JSON files do not exist."""
    validator = VideoGenerationValidator()
    
    mp4_path = tmp_path / "scene_001.mp4"
    json_path = tmp_path / "scene_001.json"
    
    with pytest.raises(VideoValidatorError) as exc:
        validator.validate(mp4_path, json_path, 5.0, "1920x1080")
    assert "Generated video asset not found" in str(exc.value)


def test_configuration_loading_checks():
    """Verifies that CONFIG parses the video generation parameters correctly."""
    from config import CONFIG
    assert CONFIG.video_generation is not None
    assert CONFIG.video_generation.video_provider == "gemini"
    assert CONFIG.video_generation.default_duration == 5.0
    assert CONFIG.video_generation.fps == 30
    assert CONFIG.video_generation.resolution == "1920x1080"
