import logging
import re
import time
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Any
from models import (
    OptimizedPromptPackage, ProductionPackage, AudioPackage, AudioAsset, AudioMetadata,
    PromptType
)
from narration.provider import GeminiTTSProvider
from narration.writer import NarrationGenerationWriter
from narration.validator import NarrationGenerationValidator

logger = logging.getLogger(__name__)

class NarrationGenerationEngine:
    """Orchestrates Text-to-Speech synthesis calls, file saving, and quality validation."""

    def __init__(self, output_dir: Path | str | None = None, provider: Any = None):
        self.output_dir = Path(output_dir) if output_dir else Path("07_audio")
        self.provider = provider or GeminiTTSProvider()
        self.writer = NarrationGenerationWriter(self.output_dir)
        self.validator = NarrationGenerationValidator(self.provider)

    def generate(
        self,
        optimized_package: OptimizedPromptPackage,
        production_package: ProductionPackage
    ) -> AudioPackage:
        """Generates scene narration WAV clips from scene narration scripts.

        Args:
            optimized_package: Target OptimizedPromptPackage source.
            production_package: Loaded ProductionPackage containing the base scenes scripts.

        Returns:
            AudioPackage: Populated audio assets and validation cards list.
        """
        logger.info("Initializing Narration Generation Engine sequence (TASK-022)...")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        audio_assets_list: List[AudioAsset] = []
        metadata_list: List[AudioMetadata] = []

        # Default Audio Settings
        voice = "Female Friendly"
        language = production_package.project.story.language or "English"
        sample_rate = 24000
        provider_name = self.provider.__class__.__name__
        model_name = getattr(self.provider, "model_name", "unknown")

        for scene in production_package.project.scenes:
            # Format sequence number: e.g. scene_001
            seq_num = f"scene_{scene.sequence_number:03d}"
            wav_name = f"{seq_num}.wav"
            json_name = f"{seq_num}.json"

            narration_text = scene.narration or ""
            if not narration_text.strip():
                logger.warning(f"Scene {seq_num} has empty narration. Skipping audio generation.")
                continue

            logger.info(f"Generating narration voiceover for scene: {seq_num}...")

            start_time = time.time()
            try:
                # 1. Call Speech generator
                audio_bytes = self.provider.generate_audio(
                    text=narration_text,
                    voice=voice,
                    language=language,
                    sample_rate=sample_rate
                )

                gen_duration = time.time() - start_time

                # 2. Save physical audio WAV
                wav_path = self.writer.write_audio(wav_name, audio_bytes)

                # 3. Calculate actual duration (read frames)
                import wave
                with wave.open(str(wav_path), "rb") as f:
                    rate = f.getframerate()
                    frames = f.getnframes()
                    actual_duration = frames / rate

                # 4. Build Metadata card
                timestamp_str = datetime.utcnow().isoformat() + "Z"
                meta = AudioMetadata(
                    provider=provider_name,
                    model=model_name,
                    voice=voice,
                    language=language,
                    duration=actual_duration,
                    sample_rate=sample_rate,
                    generation_time=gen_duration,
                    timestamp=timestamp_str,
                    output_path=str(wav_path)
                )

                # 5. Save JSON metadata card
                json_path = self.writer.write_metadata(json_name, meta)

                # 6. Validate output quality checks
                self.validator.validate(wav_path, json_path, sample_rate)

                # 7. Collect
                audio_assets_list.append(AudioAsset(
                    file_path=str(wav_path),
                    duration=actual_duration,
                    sample_rate=sample_rate
                ))
                metadata_list.append(meta)

            except Exception as e:
                logger.error(f"Narration generation failed for scene '{seq_num}': {e}")
                raise RuntimeError(f"Scene narration audio sequence crashed on '{seq_num}': {e}") from e

        audio_package = AudioPackage(
            audio_assets=audio_assets_list,
            metadata=metadata_list
        )

        logger.info(
            f"Narration Generation Engine completed successfully. "
            f"Rendered {len(audio_assets_list)} narration WAV files inside {self.output_dir}"
        )
        return audio_package
