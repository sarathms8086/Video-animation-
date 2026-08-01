import logging
import re
import time
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Any
from models import (
    OptimizedPromptPackage, VideoPackage, VideoAsset, VideoMetadata,
    PromptType
)
from video_generation.provider import GeminiVideoProvider
from video_generation.writer import VideoGenerationWriter
from video_generation.validator import VideoGenerationValidator

logger = logging.getLogger(__name__)

class VideoGenerationEngine:
    """Orchestrates scene image loading, video synthesis client calls, file saving, and quality checks."""

    def __init__(
        self,
        output_dir: Path | str | None = None,
        images_dir: Path | str | None = None,
        provider: Any = None
    ):
        self.output_dir = Path(output_dir) if output_dir else Path("06_videos")
        self.images_dir = Path(images_dir) if images_dir else Path("05_images")
        self.provider = provider or GeminiVideoProvider()
        self.writer = VideoGenerationWriter(self.output_dir)
        self.validator = VideoGenerationValidator(self.provider)

    def generate(self, optimized_package: OptimizedPromptPackage) -> VideoPackage:
        """Executes clip rendering flow for all optimized scene files.

        Args:
            optimized_package: Validated OptimizedPromptPackage input source.

        Returns:
            VideoPackage: Aggregated video assets and metadata descriptors.
        """
        from config import CONFIG
        logger.info("Initializing Video Generation Engine sequence (TASK-021)...")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        videos_list: List[VideoAsset] = []
        metadata_list: List[VideoMetadata] = []

        # Load video generation configurations
        v_conf = CONFIG.video_generation
        duration = v_conf.default_duration
        fps = v_conf.fps
        resolution = v_conf.resolution
        provider_name = self.provider.__class__.__name__
        model_name = getattr(self.provider, "model_name", "unknown")

        for opt_f in optimized_package.optimized_files:
            if opt_f.prompt_type != PromptType.SCENE:
                continue

            # Parse scene name sequence
            match = re.match(r'(scene_\d+)', opt_f.name)
            base_scene_name = match.group(1) if match else opt_f.name.replace("_optimized.md", "")
            
            mp4_name = f"{base_scene_name}.mp4"
            json_name = f"{base_scene_name}.json"
            png_name = f"{base_scene_name}.png"
            
            source_image_path = self.images_dir / png_name
            if not source_image_path.exists():
                raise FileNotFoundError(
                    f"Required scene image source file '{png_name}' was not found in directory: {self.images_dir}"
                )

            logger.info(f"Processing video generation for: {base_scene_name}...")

            # Parse prompt content
            prompt_text, negative_prompt = self._parse_prompt_content(opt_f.content, optimized_package.negative_prompt)

            start_time = time.time()
            try:
                # Call Provider client
                video_bytes = self.provider.generate_video(
                    image_path=source_image_path,
                    prompt=prompt_text,
                    duration=duration,
                    fps=fps,
                    resolution=resolution
                )
                
                gen_duration = time.time() - start_time

                # Save MP4 video file
                mp4_path = self.writer.write_video(mp4_name, video_bytes)

                # Build Metadata card
                timestamp_str = datetime.utcnow().isoformat() + "Z"
                meta = VideoMetadata(
                    provider=provider_name,
                    model=model_name,
                    source_image=str(source_image_path.resolve()),
                    prompt=prompt_text,
                    duration=duration,
                    resolution=resolution,
                    fps=fps,
                    generation_time=gen_duration,
                    timestamp=timestamp_str,
                    output_path=str(mp4_path),
                    cost=None
                )

                # Save JSON metadata card
                json_path = self.writer.write_metadata(json_name, meta)

                # Validate
                self.validator.validate(mp4_path, json_path, duration, resolution)

                # Collect
                videos_list.append(VideoAsset(
                    file_path=str(mp4_path),
                    duration=duration,
                    resolution=resolution,
                    fps=fps
                ))
                metadata_list.append(meta)

            except Exception as e:
                logger.error(f"Video generation failed for scene '{base_scene_name}': {e}")
                raise RuntimeError(f"Scene video generation sequence crashed on '{base_scene_name}': {e}") from e

        video_package = VideoPackage(
            videos=videos_list,
            metadata=metadata_list
        )

        logger.info(
            f"Video Generation Engine completed successfully. "
            f"Rendered {len(videos_list)} scene video clips inside {self.output_dir}"
        )
        return video_package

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
