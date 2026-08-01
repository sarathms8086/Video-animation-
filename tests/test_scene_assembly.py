import pytest
import json
import wave
import subprocess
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
    ImageSettings, ScenePackage
)
from scene_assembly.assembler import SceneAssemblyEngine
from scene_assembly.validator import SceneAssemblyValidator, SceneAssemblyValidationError


@pytest.fixture
def mock_optimized_package():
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


def test_scene_assembly_engine_flow(mock_optimized_package, tmp_path):
    """Verifies that SceneAssemblyEngine merges video and audio tracks, outputting final MP4s and metadata cards."""
    images_dir = tmp_path / "images"
    videos_dir = tmp_path / "videos"
    audio_dir = tmp_path / "audio"
    scenes_dir = tmp_path / "scenes"
    
    images_dir.mkdir()
    videos_dir.mkdir()
    audio_dir.mkdir()
    scenes_dir.mkdir()

    # 1. Create a dummy PNG image
    from PIL import Image
    img_path = images_dir / "scene_001.png"
    img = Image.new("RGB", (1920, 1080), color="green")
    img.save(img_path, format="PNG")

    # 2. Create a dummy WAV file (3 seconds)
    wav_path = audio_dir / "scene_001.wav"
    with wave.open(str(wav_path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(b"\x00" * 24000 * 3 * 2)  # 3 seconds of silence

    # 3. Create a dummy MP4 file (5 seconds) using FFmpeg loop of the image
    video_input_path = videos_dir / "scene_001.mp4"
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(img_path),
        "-c:v", "libx264", "-t", "5.0", "-pix_fmt", "yuv420p",
        "-vf", "scale=1920:1080", "-r", "30", str(video_input_path)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # 4. Run assembler engine
    engine = SceneAssemblyEngine(
        output_dir=scenes_dir,
        videos_dir=videos_dir,
        audio_dir=audio_dir,
        images_dir=images_dir
    )
    pkg = engine.generate(mock_optimized_package)

    assert len(pkg.scenes) == 1
    assert len(pkg.metadata) == 1

    final_mp4 = scenes_dir / "scene_001_final.mp4"
    json_card = scenes_dir / "scene_001.json"

    assert final_mp4.exists()
    assert json_card.exists()

    # Verify that metadata reports correct values
    with json_card.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["duration"] == 3.0  # Duration should match audio narration length
    assert meta["resolution"] == "1920x1080"
    assert "scene_001_final.mp4" in meta["output_path"]


def test_validator_fails_if_audio_track_missing(tmp_path):
    """Verifies that validation fails if the output MP4 does not contain an audio track."""
    validator = SceneAssemblyValidator()

    img_path = tmp_path / "scene_001.png"
    from PIL import Image
    img = Image.new("RGB", (1920, 1080), color="blue")
    img.save(img_path, format="PNG")

    # Compile an MP4 with ONLY video stream (no audio stream)
    mp4_path = tmp_path / "scene_001_final.mp4"
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(img_path),
        "-c:v", "libx264", "-t", "2.0", "-pix_fmt", "yuv420p",
        "-vf", "scale=1920:1080", "-r", "30", str(mp4_path)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # Write dummy metadata card
    json_path = tmp_path / "scene_001.json"
    meta_data = {
        "video_path": "test",
        "audio_path": "test",
        "output_path": str(mp4_path),
        "duration": 2.0,
        "resolution": "1920x1080",
        "fps": 30,
        "codec": "h264/aac",
        "assembly_time": 0.5,
        "timestamp": "2026-08-01T00:00:00Z"
    }
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(meta_data, f)

    with pytest.raises(SceneAssemblyValidationError) as exc:
        validator.validate(mp4_path, json_path, "1920x1080")

    assert "No audio track stream detected" in str(exc.value)
