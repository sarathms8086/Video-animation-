import json
import logging
from pathlib import Path
from models import MovieMetadata

logger = logging.getLogger(__name__)

class MovieBuilderWriter:
    """Handles writing concat file lists, movie metadata JSONs, and pipeline reports to disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write_concat_list(self, filename: str, scene_paths: list[str]) -> Path:
        """Writes scene files list in FFmpeg concat format.

        Args:
            filename: e.g. "concat_list.txt"
            scene_paths: List of absolute file paths to scenes.

        Returns:
            Path: Written list file path.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Writing FFmpeg concat list: {file_path}")
        
        try:
            with file_path.open("w", encoding="utf-8") as out:
                for path in scene_paths:
                    # Escape single quotes in path if present, though rare
                    clean_path = str(path).replace("'", "'\\''")
                    out.write(f"file '{clean_path}'\n")
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write concat list file {filename}: {e}")
            raise IOError(f"Could not write concat list {filename}: {e}") from e

    def write_metadata(self, filename: str, metadata: MovieMetadata) -> Path:
        """Serializes MovieMetadata to JSON.

        Args:
            filename: e.g. "movie_metadata.json"
            metadata: Populated MovieMetadata instance.

        Returns:
            Path: Written metadata card path.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Writing movie metadata JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                out.write(metadata.model_dump_json(indent=2))
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write movie metadata JSON {filename}: {e}")
            raise IOError(f"Could not write movie metadata JSON {filename}: {e}") from e

    def write_report(self, filename: str, report_data: dict) -> Path:
        """Writes the final execution report to JSON.

        Args:
            filename: e.g. "pipeline_report.json"
            report_data: Dictionary of execution diagnostics.

        Returns:
            Path: Written report path.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / filename
        logger.info(f"Writing final pipeline report JSON to: {file_path}")
        try:
            with file_path.open("w", encoding="utf-8") as out:
                json.dump(report_data, out, indent=2)
            return file_path.resolve()
        except Exception as e:
            logger.error(f"Failed to write pipeline report JSON {filename}: {e}")
            raise IOError(f"Could not write pipeline report JSON {filename}: {e}") from e
