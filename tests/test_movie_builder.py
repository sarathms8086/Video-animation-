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
    ProductionPackage, Project, Story, Scene, MoviePackage
)
from movie_builder.builder import MovieBuilder
from movie_builder.validator import MovieBuilderValidator, MovieBuilderValidationError


@pytest.fixture
def mock_production_package():
    project = Project(id="test_movie_proj")
    project.story = Story(
        title="Fluffy Tail",
        summary="A story about Pip.",
        setting="Forest",
        tone="Inspirational",
        language="English",
        target_age="Kids"
    )
    # Two scenes
    s1 = Scene(
        id="s1",
        sequence_number=1,
        title="Pip climbs the tree",
        location="Sunny Pine Forest",
        narration="Pip climbed high up.",
        involved_characters=["Pip"],
        camera="wide angle shot"
    )
    s2 = Scene(
        id="s2",
        sequence_number=2,
        title="Pip gets the pinecone",
        location="Sunny Pine Forest",
        narration="He got a big pinecone.",
        involved_characters=["Pip"],
        camera="close up shot"
    )
    project.scenes = [s1, s2]
    return ProductionPackage(project=project)


def test_movie_builder_engine_flow(mock_production_package, tmp_path):
    """Verifies that MovieBuilder discovers sorted scenes, runs FFmpeg concat copy, and writes metadata JSON."""
    scenes_dir = tmp_path / "scenes"
    final_dir = tmp_path / "final"
    scenes_dir.mkdir()
    final_dir.mkdir()

    # 1. Create two mock finalized scene videos with audio tracks using FFmpeg loop
    from PIL import Image
    for seq in [1, 2]:
        img_path = tmp_path / f"scene_{seq}.png"
        img = Image.new("RGB", (1920, 1080), color="green" if seq == 1 else "red")
        img.save(img_path, format="PNG")

        wav_path = tmp_path / f"scene_{seq}.wav"
        with wave.open(str(wav_path), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(24000)
            f.writeframes(b"\x00" * 24000 * 2 * 2)  # 2 seconds of silence

        # Compile MP4 containing both video and audio streams
        scene_mp4 = scenes_dir / f"scene_{seq:03d}_final.mp4"
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(img_path), "-i", str(wav_path),
            "-c:v", "libx264", "-c:a", "aac", "-t", "2.0", "-pix_fmt", "yuv420p",
            "-vf", "scale=1920:1080", "-r", "30", str(scene_mp4)
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # 2. Run MovieBuilder
    builder = MovieBuilder(
        output_dir=final_dir,
        scenes_dir=scenes_dir
    )
    pkg = builder.build(mock_production_package)

    assert pkg.movie.duration == 4.0
    assert pkg.metadata.number_of_scenes == 2
    assert pkg.metadata.total_duration == 4.0

    final_movie = final_dir / "final_movie.mp4"
    json_card = final_dir / "movie_metadata.json"

    assert final_movie.exists()
    assert json_card.exists()

    # Verify that metadata reports correct values
    with json_card.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["number_of_scenes"] == 2
    assert meta["total_duration"] == 4.0
    assert "final_movie.mp4" in meta["output_path"]


def test_validator_raises_error_on_duration_mismatch(tmp_path):
    """Verifies that validation fails if compiled movie duration mismatch with scenes duration sum."""
    validator = MovieBuilderValidator()
    
    movie_path = tmp_path / "final_movie.mp4"
    json_path = tmp_path / "movie_metadata.json"

    # Create dummy image
    img_path = tmp_path / "scene.png"
    from PIL import Image
    img = Image.new("RGB", (1920, 1080), color="blue")
    img.save(img_path, format="PNG")

    wav_path = tmp_path / "scene.wav"
    with wave.open(str(wav_path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(b"\x00" * 24000 * 2 * 2)  # 2 seconds of silence

    # Compile a 2-second movie
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(img_path), "-i", str(wav_path),
        "-c:v", "libx264", "-c:a", "aac", "-t", "2.0", "-pix_fmt", "yuv420p",
        "-vf", "scale=1920:1080", "-r", "30", str(movie_path)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # Write metadata JSON card reporting expected total duration is 10 seconds (but actual movie duration is 2.0s)
    meta_data = {
        "project_id": "test",
        "number_of_scenes": 2,
        "total_duration": 10.0,
        "resolution": "1920x1080",
        "fps": 30,
        "codec": "h264/aac",
        "output_path": str(movie_path),
        "assembly_time": 0.5,
        "timestamp": "2026-08-01T00:00:00Z"
    }
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(meta_data, f)

    with pytest.raises(MovieBuilderValidationError) as exc:
        validator.validate(
            movie_path=movie_path,
            metadata_path=json_path,
            expected_scene_count=2,
            expected_total_duration=10.0
        )
    assert "does not match expected sum duration of scenes" in str(exc.value)
