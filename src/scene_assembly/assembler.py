import logging
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import List, Any
from models import (
    OptimizedPromptPackage, ScenePackage, SceneAsset, SceneMetadata,
    PromptType
)
from scene_assembly.writer import SceneAssemblyWriter
from scene_assembly.validator import SceneAssemblyValidator

logger = logging.getLogger(__name__)

class SceneAssemblyEngine:
    """Orchestrates scene video and narration synchronization, FFmpeg assembly command execution, and validations."""

    def __init__(
        self,
        output_dir: Path | str | None = None,
        videos_dir: Path | str | None = None,
        audio_dir: Path | str | None = None,
        images_dir: Path | str | None = None
    ):
        self.output_dir = Path(output_dir) if output_dir else Path("08_scenes")
        self.videos_dir = Path(videos_dir) if videos_dir else Path("06_videos")
        self.audio_dir = Path(audio_dir) if audio_dir else Path("07_audio")
        self.images_dir = Path(images_dir) if images_dir else Path("05_images")
        
        self.writer = SceneAssemblyWriter(self.output_dir)
        self.validator = SceneAssemblyValidator()

    def generate(self, optimized_package: OptimizedPromptPackage) -> ScenePackage:
        """Assembles video and audio tracks for all scenes.

        Args:
            optimized_package: Validated OptimizedPromptPackage input source.

        Returns:
            ScenePackage: Aggregated assembled scene assets and metadata lists.
        """
        from config import CONFIG
        logger.info("Initializing Scene Assembly Engine sequence (TASK-023)...")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        scenes_list: List[SceneAsset] = []
        metadata_list: List[SceneMetadata] = []

        # Load settings
        resolution = CONFIG.video_generation.resolution
        fps = CONFIG.video_generation.fps

        for opt_f in optimized_package.optimized_files:
            if opt_f.prompt_type != PromptType.SCENE:
                continue

            # Parse scene sequence
            match = re.match(r'(scene_\d+)', opt_f.name)
            base_scene_name = match.group(1) if match else opt_f.name.replace("_optimized.md", "")

            mp4_name = f"{base_scene_name}.mp4"
            wav_name = f"{base_scene_name}.wav"
            final_mp4_name = f"{base_scene_name}_final.mp4"
            json_name = f"{base_scene_name}.json"
            png_name = f"{base_scene_name}.png"

            # Check input files exist
            video_input_path = self.videos_dir / mp4_name
            audio_input_path = self.audio_dir / wav_name
            source_image_path = self.images_dir / png_name

            if not video_input_path.exists():
                raise FileNotFoundError(f"Input scene video not found: {video_input_path}")
            if not audio_input_path.exists():
                raise FileNotFoundError(f"Input narration audio not found: {audio_input_path}")

            logger.info(f"Assembling scene elements: {base_scene_name}...")

            # 1. Probe audio duration
            audio_duration = self._get_audio_duration(audio_input_path)
            
            # 2. Probe video duration
            video_duration = self._get_video_duration(video_input_path)

            start_time = time.time()
            final_mp4_path = self.output_dir / final_mp4_name

            try:
                # 3. Synchronize durations & merge
                # E.g. if the audio is longer than video, re-generate looping video from source image to avoid freezes
                # If video is longer than audio, we can merge and cut to shortest using -shortest (no re-encoding)
                if video_duration < audio_duration and source_image_path.exists():
                    logger.info(
                        f"Video duration ({video_duration:.2f}s) is shorter than narration audio duration ({audio_duration:.2f}s). "
                        f"Re-generating loop video from source image to match narration duration perfectly."
                    )
                    vf_scale = resolution.replace("x", ":")
                    cmd = [
                        "ffmpeg", "-y", "-loop", "1", "-i", str(source_image_path),
                        "-i", str(audio_input_path), "-c:v", "libx264", "-c:a", "aac",
                        "-t", f"{audio_duration:.3f}", "-pix_fmt", "yuv420p",
                        "-vf", f"scale={vf_scale}", "-r", str(fps), str(final_mp4_path)
                    ]
                else:
                    # Video is longer than or equal to audio. Cut video to audio length.
                    # Use -shortest and copy video codec to preserve 100% original quality
                    logger.info(
                        f"Video duration ({video_duration:.2f}s) matches or exceeds narration audio duration ({audio_duration:.2f}s). "
                        f"Merging tracks and trimming using copy codec."
                    )
                    cmd = [
                        "ffmpeg", "-y", "-i", str(video_input_path), "-i", str(audio_input_path),
                        "-c:v", "copy", "-c:a", "aac", "-map", "0:v:0", "-map", "1:a:0",
                        "-shortest", str(final_mp4_path)
                    ]

                logger.info(f"Running FFmpeg assembly: {' '.join(cmd)}")
                result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

                if result.returncode != 0:
                    error_msg = result.stderr.decode("utf-8", errors="replace")
                    logger.error(f"FFmpeg assembly execution failed: {error_msg}")
                    raise RuntimeError(f"FFmpeg assembly failed: {error_msg}")

                assembly_duration = time.time() - start_time

                # 4. Build Metadata card
                timestamp_str = datetime.utcnow().isoformat() + "Z"
                meta = SceneMetadata(
                    video_path=str(video_input_path.resolve()),
                    audio_path=str(audio_input_path.resolve()),
                    output_path=str(final_mp4_path.resolve()),
                    duration=audio_duration,
                    resolution=resolution,
                    fps=fps,
                    codec="h264/aac",
                    assembly_time=assembly_duration,
                    timestamp=timestamp_str
                )

                # 5. Save JSON metadata card
                json_path = self.writer.write_metadata(json_name, meta)

                # 6. Validate output
                self.validator.validate(final_mp4_path, json_path, resolution)

                # Collect
                scenes_list.append(SceneAsset(
                    file_path=str(final_mp4_path),
                    duration=audio_duration,
                    resolution=resolution,
                    fps=fps
                ))
                metadata_list.append(meta)

            except Exception as e:
                logger.error(f"Scene assembly failed for '{base_scene_name}': {e}")
                raise RuntimeError(f"Scene assembly sequence crashed on '{base_scene_name}': {e}") from e

        scene_package = ScenePackage(
            scenes=scenes_list,
            metadata=metadata_list
        )

        logger.info(
            f"Scene Assembly Engine completed successfully. "
            f"Assembled {len(scenes_list)} finalized scene clips inside {self.output_dir}"
        )
        return scene_package

    def _get_audio_duration(self, audio_path: Path) -> float:
        """Probes the narration WAV duration using ffprobe."""
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(result.stdout.strip())

    def _get_video_duration(self, video_path: Path) -> float:
        """Probes the scene video MP4 duration using ffprobe."""
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(result.stdout.strip())
