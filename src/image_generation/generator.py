import logging
import re
import time
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Any
from models import (
    OptimizedPromptPackage, ImagePackage, ImageAsset, ImageMetadata,
    PromptType, ImageSettings
)
from image_generation.provider import GeminiImageProvider
from image_generation.writer import ImageGenerationWriter
from image_generation.validator import ImageGenerationValidator

logger = logging.getLogger(__name__)

class ImageGenerationEngine:
    """Orchestrates scene prompt parsing, image synthesis client requests, file writing, and quality validations."""

    def __init__(self, output_dir: Path | str | None = None, provider: Any = None):
        self.output_dir = Path(output_dir) if output_dir else Path("05_images")
        self.provider = provider or GeminiImageProvider()
        self.writer = ImageGenerationWriter(self.output_dir)
        self.validator = ImageGenerationValidator()

    def generate(self, optimized_package: OptimizedPromptPackage) -> ImagePackage:
        """Executes rendering flow for all optimized scene files.

        Args:
            optimized_package: Validated OptimizedPromptPackage input source.

        Returns:
            ImagePackage: Aggregated image assets and execution logs.
        """
        logger.info("Initializing Image Generation Engine sequence...")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        images_list: List[ImageAsset] = []
        metadata_list: List[ImageMetadata] = []

        # Target settings
        resolution = optimized_package.image_settings.resolution
        provider_name = self.provider.__class__.__name__
        model_name = getattr(self.provider, "model_name", "unknown")

        for opt_f in optimized_package.optimized_files:
            # Only generate images for Scene prompt types
            if opt_f.prompt_type != PromptType.SCENE:
                continue

            # Parse scene name sequence
            # E.g. scene_001_optimized.md -> scene_001
            match = re.match(r'(scene_\d+)', opt_f.name)
            base_scene_name = match.group(1) if match else opt_f.name.replace("_optimized.md", "")
            
            png_name = f"{base_scene_name}.png"
            json_name = f"{base_scene_name}.json"

            logger.info(f"Processing scene generation: {opt_f.name} -> {png_name}")

            # Parse optimized prompt content to extract raw prompt text and negative prompt
            prompt_text, negative_prompt = self._parse_prompt_content(opt_f.content, optimized_package.negative_prompt)

            start_time = time.time()
            try:
                # Call Provider client
                image_bytes = self.provider.generate_image(
                    prompt=prompt_text,
                    negative_prompt=negative_prompt,
                    resolution=resolution
                )
                
                gen_duration = time.time() - start_time

                # Save PNG
                png_path = self.writer.write_image(png_name, image_bytes)

                # Build Metadata card
                timestamp_str = datetime.utcnow().isoformat() + "Z"
                meta = ImageMetadata(
                    provider=provider_name,
                    model=model_name,
                    prompt=prompt_text,
                    negative_prompt=negative_prompt,
                    seed=None,
                    resolution=resolution,
                    generation_time=gen_duration,
                    timestamp=timestamp_str,
                    file_path=str(png_path)
                )

                # Save JSON metadata
                json_path = self.writer.write_metadata(json_name, meta)

                # Validate outputs
                self.validator.validate(png_path, json_path, resolution)

                # Collect
                images_list.append(ImageAsset(
                    file_path=str(png_path),
                    resolution=resolution,
                    format="PNG"
                ))
                metadata_list.append(meta)

            except Exception as e:
                logger.error(f"Image generation failed for scene '{base_scene_name}': {e}")
                raise RuntimeError(f"Scene image generation sequence crashed on '{base_scene_name}': {e}") from e

        image_package = ImagePackage(
            images=images_list,
            metadata=metadata_list
        )

        logger.info(
            f"Image Generation Engine completed successfully. "
            f"Rendered {len(images_list)} scene images inside {self.output_dir}"
        )
        return image_package

    def _parse_prompt_content(self, content: str, default_negative: str) -> Tuple[str, str]:
        """Parses optimized markdown prompt content using regex to extract raw prompt text and negative prompts."""
        prompt = ""
        prompt_match = re.search(r'\*\*Prompt\*\*:\s*(.*)', content)
        if prompt_match:
            prompt = prompt_match.group(1).strip()
        else:
            prompt_match = re.search(r'Prompt:\s*(.*)', content)
            if prompt_match:
                prompt = prompt_match.group(1).strip()
            else:
                lines = [l.strip() for l in content.split('\n') if l.strip()]
                # Find first non-header line
                for l in lines:
                    if not l.startswith('#') and ':' not in l:
                        prompt = l
                        break
                if not prompt and lines:
                    prompt = lines[0]

        # Extract negative prompt
        neg_prompt = default_negative
        neg_match = re.search(r'\*\*Negative Prompt\*\*:\s*(.*)', content)
        if neg_match:
            neg_prompt = neg_match.group(1).strip()
        else:
            neg_match = re.search(r'Negative Prompt:\s*(.*)', content)
            if neg_match:
                neg_prompt = neg_match.group(1).strip()

        return prompt, neg_prompt
