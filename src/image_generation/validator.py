import json
import logging
from pathlib import Path
from PIL import Image

logger = logging.getLogger(__name__)

class ImageValidatorError(ValueError):
    """Exception raised when generated image validation checks fail."""
    pass

class ImageGenerationValidator:
    """Validates physical image assets on disk and correctness of metadata JSON descriptors."""

    def validate(self, image_path: Path | str, metadata_path: Path | str, expected_resolution: str) -> None:
        """Verifies existence, format, resolution alignment, readability, and metadata content.

        Args:
            image_path: Path to PNG image file.
            metadata_path: Path to JSON metadata file.
            expected_resolution: Expected dimension string, e.g. "1920x1080".

        Raises:
            ImageValidatorError: If any quality check fails.
        """
        img_p = Path(image_path)
        meta_p = Path(metadata_path)

        # 1. Verify existence
        if not img_p.exists():
            raise ImageValidatorError(f"Generated image asset not found at: {img_p}")

        if not meta_p.exists():
            raise ImageValidatorError(f"Generated image metadata file not found at: {meta_p}")

        # 2. Verify PNG Format and Size Resolution
        try:
            with Image.open(img_p) as img:
                img_format = img.format or ""
                if img_format.upper() != "PNG":
                    raise ImageValidatorError(
                        f"Invalid image format detected: {img_format}. Expected: PNG."
                    )
                
                # Check resolution matches expected dimensions
                width, height = img.size
                actual_res = f"{width}x{height}"
                
                # Parse expected dimensions
                expected_width, expected_height = 1920, 1080
                if "x" in expected_resolution:
                    try:
                        expected_width, expected_height = map(int, expected_resolution.split("x"))
                    except ValueError:
                        pass
                
                if (width, height) != (expected_width, expected_height):
                    raise ImageValidatorError(
                        f"Image resolution mismatch. Actual: {actual_res}, Expected: {expected_resolution}."
                    )

                logger.info(f"Physical image asset validation passed. Path: {img_p}, Size: {actual_res}")

        except ImageValidatorError:
            raise
        except Exception as e:
            raise ImageValidatorError(f"Image file is corrupted or unreadable: {e}") from e

        # 3. Verify Metadata contents
        try:
            with meta_p.open("r", encoding="utf-8") as f:
                meta = json.load(f)
            
            required_keys = ["provider", "model", "prompt", "negative_prompt", "resolution", "generation_time", "timestamp", "file_path"]
            missing_keys = [k for k in required_keys if k not in meta]
            if missing_keys:
                raise ImageValidatorError(
                    f"Metadata JSON card '{meta_p.name}' is missing required fields: {missing_keys}"
                )

            logger.info(f"Metadata JSON descriptor validation passed: {meta_p}")

        except ImageValidatorError:
            raise
        except Exception as e:
            raise ImageValidatorError(f"Metadata JSON file is corrupted or unreadable: {e}") from e
