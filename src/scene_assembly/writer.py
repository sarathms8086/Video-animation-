import json
import logging
from pathlib import Path
from models import SceneMetadata

logger = logging.getLogger(__name__)

class SceneAssemblyWriter:
    """Handles serialization of assembled scene metadata json descriptors to disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write_metadata(self, filename: str, metadata: SceneMetadata) -> Path:
        """Serializes SceneMetadata model as JSON file.

        Args:
            filename: e.g. "scene_001.json"
            metadata: Populated metadata model instance.

        Returns:
            Path: Absolute path of written JSON file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving assembled scene metadata JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                out.write(metadata.model_dump_json(indent=2))
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write scene metadata JSON {filename}: {e}")
            raise IOError(f"Could not write scene metadata JSON {filename}: {e}") from e
