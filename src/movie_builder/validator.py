import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)

class MovieBuilderValidationError(ValueError):
    """Exception raised when movie builder validation quality checks fail."""
    pass

class MovieBuilderValidator:
    """Enforces technical quality checks on finalized compiled movie MP4 files."""

    def validate(
        self,
        movie_path: Path | str,
        metadata_path: Path | str,
        expected_scene_count: int,
        expected_total_duration: float
    ) -> None:
        """Validates physical movie existence, playability, streams, scene inclusion, and metadata JSON structure.

        Args:
            movie_path: Path to finalized final_movie.mp4.
            metadata_path: Path to movie_metadata.json.
            expected_scene_count: Number of scenes merged.
            expected_total_duration: Total expected sum duration of all scenes.

        Raises:
            MovieBuilderValidationError: If any quality check fails.
        """
        mov_p = Path(movie_path)
        meta_p = Path(metadata_path)

        # 1. Verify existence
        if not mov_p.exists():
            raise MovieBuilderValidationError(f"Final movie MP4 not found at: {mov_p}")
        if not meta_p.exists():
            raise MovieBuilderValidationError(f"Movie metadata JSON file not found at: {meta_p}")

        # 2. Check technical parameters using ffprobe
        try:
            if mov_p.stat().st_size == 0:
                raise MovieBuilderValidationError(f"Final movie file is empty (0 bytes): {mov_p}")

            # Run ffprobe to get duration and streams
            cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                "-of", "default=noprint_wrappers=1", str(mov_p)
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            output = result.stdout.lower()

            # Verify audio stream is present
            if "codec_type=audio" not in output:
                raise MovieBuilderValidationError(
                    f"Validation failed: No audio track stream detected in final movie MP4: {mov_p}"
                )

            # Verify duration is positive and matches total expected duration (with 0.5s tolerance)
            duration_match = [line for line in output.split('\n') if "duration=" in line]
            if not duration_match:
                raise MovieBuilderValidationError("Could not parse duration of finalized movie.")
                
            actual_duration = float(duration_match[0].split('=')[1].strip())
            
            if actual_duration <= 0.0:
                raise MovieBuilderValidationError(
                    f"Validation failed: Finalized movie duration is non-positive: {actual_duration}s"
                )

            tolerance = 0.5
            if abs(actual_duration - expected_total_duration) > tolerance:
                raise MovieBuilderValidationError(
                    f"Validation failed: Final movie duration ({actual_duration:.2f}s) "
                    f"does not match expected sum duration of scenes ({expected_total_duration:.2f}s)."
                )

            logger.info(f"Finalized movie validation passed for: {mov_p}")

        except MovieBuilderValidationError:
            raise
        except Exception as e:
            logger.error(f"Technical validation failed: {e}")
            raise MovieBuilderValidationError(f"Movie validation checks crashed: {e}") from e

        # 3. Check JSON metadata parameters
        try:
            with meta_p.open("r", encoding="utf-8") as f:
                meta = json.load(f)

            required_keys = ["project_id", "number_of_scenes", "total_duration", "resolution", "fps", "codec", "output_path", "assembly_time", "timestamp"]
            missing_keys = [k for k in required_keys if k not in meta]
            if missing_keys:
                raise MovieBuilderValidationError(
                    f"Movie metadata JSON is missing required fields: {missing_keys}"
                )
            
            if meta["number_of_scenes"] != expected_scene_count:
                raise MovieBuilderValidationError(
                    f"Metadata scene count mismatch. Expected: {expected_scene_count}, Got: {meta['number_of_scenes']}"
                )

        except MovieBuilderValidationError:
            raise
        except Exception as e:
            raise MovieBuilderValidationError(f"Metadata JSON parsing failed: {e}") from e
