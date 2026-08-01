import json
import logging
from pathlib import Path
from models import VideoMetadata

logger = logging.getLogger(__name__)

class VideoGenerationWriter:
    """Saves raw MP4 video assets and serializes metadata json cards to disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write_video(self, filename: str, video_bytes: bytes) -> Path:
        """Saves raw bytes as MP4 video file.

        Args:
            filename: e.g. "scene_001.mp4"
            video_bytes: Raw MP4 bytes.

        Returns:
            Path: Absolute path of written file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving video file to: {file_path}")
        try:
            with file_path.open("wb") as out:
                out.write(video_bytes)
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write video file {filename}: {e}")
            raise IOError(f"Could not write video asset {filename}: {e}") from e

    def write_metadata(self, filename: str, metadata: VideoMetadata) -> Path:
        """Serializes VideoMetadata model as JSON file.

        Args:
            filename: e.g. "scene_001.json"
            metadata: Populated metadata model instance.

        Returns:
            Path: Absolute path of written JSON file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving video metadata JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                out.write(metadata.model_dump_json(indent=2))
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write video metadata JSON {filename}: {e}")
            raise IOError(f"Could not write video metadata JSON {filename}: {e}") from e
