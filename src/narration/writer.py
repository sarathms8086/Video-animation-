import json
import logging
from pathlib import Path
from models import AudioMetadata

logger = logging.getLogger(__name__)

class NarrationGenerationWriter:
    """Saves raw WAV audio assets and serializes metadata json cards to disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write_audio(self, filename: str, audio_bytes: bytes) -> Path:
        """Saves raw bytes as WAV audio file.

        Args:
            filename: e.g. "scene_001.wav"
            audio_bytes: Raw WAV bytes.

        Returns:
            Path: Absolute path of written file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving WAV audio file to: {file_path}")
        try:
            with file_path.open("wb") as out:
                out.write(audio_bytes)
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write audio WAV {filename}: {e}")
            raise IOError(f"Could not write audio WAV {filename}: {e}") from e

    def write_metadata(self, filename: str, metadata: AudioMetadata) -> Path:
        """Serializes AudioMetadata model as JSON file.

        Args:
            filename: e.g. "scene_001.json"
            metadata: Populated metadata model instance.

        Returns:
            Path: Absolute path of written JSON file.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Saving narration metadata JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                out.write(metadata.model_dump_json(indent=2))
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write narration metadata JSON {filename}: {e}")
            raise IOError(f"Could not write narration metadata JSON {filename}: {e}") from e
