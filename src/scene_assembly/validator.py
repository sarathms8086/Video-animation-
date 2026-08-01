import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)

class SceneAssemblyValidationError(ValueError):
    """Exception raised when assembled scene validation quality checks fail."""
    pass

class SceneAssemblyValidator:
    """Enforces technical quality checks on finalized assembled scene MP4 files."""

    def validate(
        self,
        video_path: Path | str,
        metadata_path: Path | str,
        expected_resolution: str
    ) -> None:
        """Validates physical finalized scene MP4 properties, presence of audio, and metadata card attributes.

        Args:
            video_path: Path to the finalized MP4 file.
            metadata_path: Path to the JSON metadata file.
            expected_resolution: Target width x height, e.g. "1920x1080".

        Raises:
            SceneAssemblyValidationError: If any quality check fails.
        """
        v_p = Path(video_path)
        meta_p = Path(metadata_path)

        # 1. Verify existence
        if not v_p.exists():
            raise SceneAssemblyValidationError(f"Finalized scene MP4 not found at: {v_p}")
        if not meta_p.exists():
            raise SceneAssemblyValidationError(f"Scene metadata JSON card not found at: {meta_p}")

        # 2. Check format, specs, and playability using ffprobe
        try:
            # Check file size > 0
            if v_p.stat().st_size == 0:
                raise SceneAssemblyValidationError(f"Finalized MP4 file is empty (0 bytes): {v_p}")

            # Run ffprobe to get duration, resolution, streams
            cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                "-of", "default=noprint_wrappers=1", str(v_p)
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            output = result.stdout.lower()

            # Verify video stream resolution size matches expected
            expected_width, expected_height = 1920, 1080
            if "x" in expected_resolution:
                try:
                    expected_width, expected_height = map(int, expected_resolution.split("x"))
                except ValueError:
                    pass

            # Check if expected size matches in ffprobe output
            if f"width={expected_width}" not in output or f"height={expected_height}" not in output:
                raise SceneAssemblyValidationError(
                    f"Assembled video dimensions mismatch. Expected: {expected_resolution}. Output: {output}"
                )

            # Verify audio stream is present
            if "codec_type=audio" not in output:
                raise SceneAssemblyValidationError(
                    f"Validation failed: No audio track stream detected in finalized scene MP4: {v_p}"
                )

            # Verify duration is positive
            # E.g. find duration=X
            duration_match = [line for line in output.split('\n') if "duration=" in line]
            if duration_match:
                duration_val = float(duration_match[0].split('=')[1].strip())
                if duration_val <= 0.0:
                    raise SceneAssemblyValidationError(
                        f"Validation failed: Video duration is non-positive: {duration_val}s"
                    )

            logger.info(f"Assembled scene validation passed for: {v_p}")

        except SceneAssemblyValidationError:
            raise
        except Exception as e:
            logger.error(f"Technical validation failed: {e}")
            raise SceneAssemblyValidationError(f"Scene validation checks crashed: {e}") from e

        # 3. Check JSON metadata parameters
        try:
            with meta_p.open("r", encoding="utf-8") as f:
                meta = json.load(f)

            required_keys = ["video_path", "audio_path", "output_path", "duration", "resolution", "fps", "codec", "assembly_time", "timestamp"]
            missing_keys = [k for k in required_keys if k not in meta]
            if missing_keys:
                raise SceneAssemblyValidationError(
                    f"Metadata JSON card '{meta_p.name}' is missing required fields: {missing_keys}"
                )
        except SceneAssemblyValidationError:
            raise
        except Exception as e:
            raise SceneAssemblyValidationError(f"Metadata JSON parsing failed: {e}") from e
