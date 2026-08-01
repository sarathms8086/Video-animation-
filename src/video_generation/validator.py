import json
import logging
from pathlib import Path
from typing import Any
from image_generation.validator import ImageValidatorError  # Reuse generic exception or create subclasses

logger = logging.getLogger(__name__)

class VideoValidatorError(ValueError):
    """Exception raised when generated video validation checks fail."""
    pass

class VideoGenerationValidator:
    """Validates physical MP4 video assets on disk and correctness of metadata JSON descriptors."""

    def __init__(self, provider: Any = None):
        from video_generation.provider import GeminiVideoProvider
        self.provider = provider or GeminiVideoProvider()

    def validate(
        self,
        video_path: Path | str,
        metadata_path: Path | str,
        expected_duration: float,
        expected_resolution: str
    ) -> None:
        """Verifies existence, format, resolution alignment, playability, and metadata content.

        Args:
            video_path: Path to MP4 video file.
            metadata_path: Path to JSON metadata file.
            expected_duration: Expected target duration.
            expected_resolution: Expected dimension string, e.g. "1920x1080".

        Raises:
            VideoValidatorError: If any validation check fails.
        """
        v_path = Path(video_path)
        meta_p = Path(metadata_path)

        # 1. Verify existence
        if not v_path.exists():
            raise VideoValidatorError(f"Generated video asset not found at: {v_path}")

        if not meta_p.exists():
            raise VideoValidatorError(f"Generated video metadata file not found at: {meta_p}")

        # 2. Verify physical playability/readability and specifications using provider validate logic
        is_valid = self.provider.validate_video(v_path, expected_duration, expected_resolution)
        if not is_valid:
            raise VideoValidatorError(
                f"Generated video at '{v_path}' failed technical specs or ffprobe decoding checks."
            )

        # 3. Verify Metadata contents
        try:
            with meta_p.open("r", encoding="utf-8") as f:
                meta = json.load(f)
            
            required_keys = ["provider", "model", "source_image", "prompt", "duration", "resolution", "fps", "generation_time", "timestamp", "output_path"]
            missing_keys = [k for k in required_keys if k not in meta]
            if missing_keys:
                raise VideoValidatorError(
                    f"Metadata JSON card '{meta_p.name}' is missing required fields: {missing_keys}"
                )

            logger.info(f"Metadata JSON descriptor validation passed: {meta_p}")

        except VideoValidatorError:
            raise
        except Exception as e:
            raise VideoValidatorError(f"Metadata JSON file is corrupted or unreadable: {e}") from e
