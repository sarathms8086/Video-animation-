import json
import logging
from pathlib import Path
from models import ImageMetadata

logger = logging.getLogger(__name__)

class ImageGenerationWriter:
    """Saves raw PNG image assets and serializes metadata json cards to disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write_image(self, filename: str, image_bytes: bytes) -> Path:
        """Saves raw bytes as PNG image file.

        Args:
            filename: e.g. "scene_001.png"
            image_bytes: Raw image file bytes.

        Returns:
            Path: Absolute path of written file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving image file to: {file_path}")
        try:
            with file_path.open("wb") as out:
                out.write(image_bytes)
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write image file {filename}: {e}")
            raise IOError(f"Could not write image asset {filename}: {e}") from e

    def write_metadata(self, filename: str, metadata: ImageMetadata) -> Path:
        """Serializes ImageMetadata model as JSON file.

        Args:
            filename: e.g. "scene_001.json"
            metadata: Populated metadata model instance.

        Returns:
            Path: Absolute path of written JSON file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving image metadata JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                out.write(metadata.model_dump_json(indent=2))
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write metadata JSON {filename}: {e}")
            raise IOError(f"Could not write metadata JSON {filename}: {e}") from e
