import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

class AudioValidatorError(ValueError):
    """Exception raised when narration audio validation checks fail."""
    pass

class NarrationGenerationValidator:
    """Validates physical WAV narration assets on disk and correctness of metadata JSON descriptors."""

    def __init__(self, provider: Any = None):
        from narration.provider import GeminiTTSProvider
        self.provider = provider or GeminiTTSProvider()

    def validate(
        self,
        audio_path: Path | str,
        metadata_path: Path | str,
        expected_sample_rate: int
    ) -> None:
        """Verifies existence, format parameters, playability, and metadata content.

        Args:
            audio_path: Path to WAV audio file.
            metadata_path: Path to JSON metadata file.
            expected_sample_rate: Expected sample rate in Hz.

        Raises:
            AudioValidatorError: If any validation check fails.
        """
        a_path = Path(audio_path)
        meta_p = Path(metadata_path)

        # 1. Verify existence
        if not a_path.exists():
            raise AudioValidatorError(f"Generated WAV audio asset not found at: {a_path}")

        if not meta_p.exists():
            raise AudioValidatorError(f"Generated audio metadata file not found at: {meta_p}")

        # 2. Verify format parameters via provider validate logic
        is_valid = self.provider.validate_audio(a_path, expected_sample_rate)
        if not is_valid:
            raise AudioValidatorError(
                f"Generated WAV audio at '{a_path}' failed technical specs or playability checks."
            )

        # 3. Verify Metadata contents
        try:
            with meta_p.open("r", encoding="utf-8") as f:
                meta = json.load(f)
            
            required_keys = [
                "provider", "model", "voice", "language", "duration", 
                "sample_rate", "generation_time", "timestamp", "output_path"
            ]
            missing_keys = [k for k in required_keys if k not in meta]
            if missing_keys:
                raise AudioValidatorError(
                    f"Metadata JSON card '{meta_p.name}' is missing required fields: {missing_keys}"
                )

            logger.info(f"Audio metadata JSON descriptor validation passed: {meta_p}")

        except AudioValidatorError:
            raise
        except Exception as e:
            raise AudioValidatorError(f"Metadata JSON file is corrupted or unreadable: {e}") from e
