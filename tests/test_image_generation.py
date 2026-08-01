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
    ImageSettings, ImagePackage
)
from image_generation.generator import ImageGenerationEngine
from image_generation.validator import ImageGenerationValidator, ImageValidatorError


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


def test_image_generation_engine_fallback_flow(mock_optimized_package, tmp_path):
    """Verifies that the ImageGenerationEngine generates scene PNGs and JSON metadata using fallback path."""
    engine = ImageGenerationEngine(output_dir=tmp_path)
    pkg = engine.generate(mock_optimized_package)
    
    assert len(pkg.images) == 1
    assert len(pkg.metadata) == 1
    
    png_file = tmp_path / "scene_001.png"
    json_file = tmp_path / "scene_001.json"
    
    # Verify disk files
    assert png_file.exists()
    assert json_file.exists()
    
    # Verify PNG dimensions
    from PIL import Image
    with Image.open(png_file) as img:
        assert img.size == (1920, 1080)
        assert img.format == "PNG"

    # Verify JSON metadata properties
    with json_file.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["provider"] == "GeminiImageProvider"
    assert meta["resolution"] == "1920x1080"
    assert "scene_001.png" in meta["file_path"]


def test_validator_raises_error_on_missing_files(tmp_path):
    """Verifies that validator raises exception if image or JSON files do not exist."""
    validator = ImageGenerationValidator()
    
    img_path = tmp_path / "scene_001.png"
    json_path = tmp_path / "scene_001.json"
    
    with pytest.raises(ImageValidatorError) as exc:
        validator.validate(img_path, json_path, "1920x1080")
    assert "Generated image asset not found" in str(exc.value)


def test_validator_raises_error_on_resolution_mismatch(tmp_path):
    """Verifies that validator raises exception if actual image resolution doesn't match expected."""
    validator = ImageGenerationValidator()
    
    img_path = tmp_path / "scene_001.png"
    json_path = tmp_path / "scene_001.json"
    
    # Create a small 100x100 PNG
    from PIL import Image
    img = Image.new("RGB", (100, 100), color="blue")
    img.save(img_path, format="PNG")
    
    # Create valid metadata JSON
    meta_data = {
        "provider": "Mock",
        "model": "Mock",
        "prompt": "Test prompt",
        "negative_prompt": "None",
        "resolution": "1920x1080",
        "generation_time": 0.5,
        "timestamp": "2026-08-01T00:00:00Z",
        "file_path": str(img_path)
    }
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(meta_data, f)
        
    with pytest.raises(ImageValidatorError) as exc:
        validator.validate(img_path, json_path, "1920x1080")
    assert "Image resolution mismatch" in str(exc.value)


def test_gemini_image_provider_success():
    """Verifies that GeminiImageProvider successfully extracts image bytes from generate_content parts."""
    from unittest.mock import MagicMock, patch
    from image_generation.provider import GeminiImageProvider

    mock_response = MagicMock()
    mock_part = MagicMock()
    mock_part.inline_data = MagicMock()
    mock_part.inline_data.data = b"fake-gemini-image-data-png"
    
    mock_response.candidates = [
        MagicMock(content=MagicMock(parts=[mock_part]))
    ]

    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        mock_client.models.generate_content.return_value = mock_response

        provider = GeminiImageProvider(api_key="test-key", model_name="gemini-3.1-flash-image")
        result = provider.generate_image(
            prompt="A squirrel",
            negative_prompt="blurry",
            resolution="1920x1080"
        )
        
        assert result == b"fake-gemini-image-data-png"
        mock_client.models.generate_content.assert_called_once()
        
        # Verify GenerateContentConfig properties passed
        called_args = mock_client.models.generate_content.call_args[1]
        assert called_args["model"] == "gemini-3.1-flash-image"
        assert called_args["contents"] == "A squirrel"
        assert called_args["config"].response_modalities == ["IMAGE"]


def test_gemini_image_provider_expected_error_fallback():
    """Verifies that GeminiImageProvider catches expected APIErrors and safely triggers Pillow fallback."""
    from unittest.mock import MagicMock, patch
    from image_generation.provider import GeminiImageProvider
    from google.genai.errors import APIError

    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        
        # Mocking an expected APIError (status code 429 quota exceeded)
        mock_client.models.generate_content.side_effect = APIError(
            code=429, response_json={"error": {"message": "Quota exceeded"}}
        )

        provider = GeminiImageProvider(api_key="test-key", model_name="gemini-3.1-flash-image")
        result = provider.generate_image(
            prompt="A squirrel",
            negative_prompt="blurry",
            resolution="1920x1080"
        )
        
        # Pillow synthesized output should start with valid PNG header bytes
        assert result.startswith(b"\x89PNG")


def test_gemini_image_provider_unexpected_error_bubble():
    """Verifies that unexpected programmatic exceptions bypass selective fallback and bubble up."""
    from unittest.mock import MagicMock, patch
    from image_generation.provider import GeminiImageProvider

    with patch("google.genai.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client_cls.return_value = mock_client
        
        # Mocking an unexpected logic exception (e.g. ValueError or TypeError)
        mock_client.models.generate_content.side_effect = TypeError("Unexpected coding error")

        provider = GeminiImageProvider(api_key="test-key", model_name="gemini-3.1-flash-image")
        
        # Should NOT use fallback, should raise the unexpected exception
        with pytest.raises(TypeError) as exc:
            provider.generate_image(
                prompt="A squirrel",
                negative_prompt="blurry",
                resolution="1920x1080"
            )
        assert "Unexpected coding error" in str(exc.value)


def test_image_generation_engine_retry_and_logging(mock_optimized_package, tmp_path, capsys):
    """Verifies that ImageGenerationEngine integrates RetryEngine and prints Phase 7 status logs."""
    from unittest.mock import MagicMock, patch
    from image_generation.generator import ImageGenerationEngine
    from image_generation.provider import GeminiImageProvider

    mock_provider = MagicMock(spec=GeminiImageProvider)
    # Mocking first call to fail with transient error (QuotaError), and second call to succeed
    from google.genai.errors import APIError
    mock_provider.generate_image.side_effect = [
        APIError(code=429, response_json={"error": {"message": "Quota exceeded"}}),
        b"fake-success-png-bytes"
    ]
    mock_provider.__class__.__name__ = "GeminiImageProvider"
    mock_provider.model_name = "gemini-3.1-flash-image"

    engine = ImageGenerationEngine(output_dir=tmp_path, provider=mock_provider)
    
    # We patch validator since fake success bytes are not a real PNG
    with patch.object(engine.validator, "validate") as mock_validate:
        pkg = engine.generate(mock_optimized_package)
        
        # Verify provider generate_image was called twice because of retry policy
        assert mock_provider.generate_image.call_count == 2
        mock_validate.assert_called_once()
        assert len(pkg.images) == 1
        assert pkg.images[0].file_path.endswith("scene_001.png")

        # Verify Phase 7 logging format in captured stdout
        captured = capsys.readouterr()
        assert "IMAGE GENERATION" in captured.out
        assert "Scene 1" in captured.out
        assert "Provider:\nGemini" in captured.out
        assert "Model:\ngemini-3.1-flash-image" in captured.out
        assert "Resolution:\n1920x1080" in captured.out
        assert "Status:\nSUCCESS" in captured.out


