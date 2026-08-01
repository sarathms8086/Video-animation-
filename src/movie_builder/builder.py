import logging
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Any
from models import (
    ProductionPackage, MoviePackage, MovieAsset, MovieMetadata
)
from movie_builder.writer import MovieBuilderWriter
from movie_builder.validator import MovieBuilderValidator

logger = logging.getLogger(__name__)

class MovieBuilder:
    """Orchestrates scene video discovery, ordering, FFmpeg concat list generation, merging, and validations."""

    def __init__(
        self,
        output_dir: Path | str | None = None,
        scenes_dir: Path | str | None = None
    ):
        self.output_dir = Path(output_dir) if output_dir else Path("09_final")
        self.scenes_dir = Path(scenes_dir) if scenes_dir else Path("08_scenes")
        
        self.writer = MovieBuilderWriter(self.output_dir)
        self.validator = MovieBuilderValidator()

    def build(self, production_package: ProductionPackage) -> MoviePackage:
        """Discovers, sorts, and compiles all scene finalized videos into a final movie MP4.

        Args:
            production_package: Loaded ProductionPackage context.

        Returns:
            MoviePackage: Populated asset and metadata models.
        """
        logger.info("Initializing Final Movie Builder stages (TASK-04)...")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Discover all final MP4 scenes in directory
        scene_files = list(self.scenes_dir.glob("scene_*_final.mp4"))
        if not scene_files:
            raise FileNotFoundError(f"No scene finalized videos found in: {self.scenes_dir}")

        # Sort scene files numerically by parsing digits: scene_001_final.mp4 -> 1
        def parse_scene_num(path: Path) -> int:
            match = re.search(r'scene_(\d+)', path.name)
            return int(match.group(1)) if match else 99999
        
        sorted_scenes = sorted(scene_files, key=parse_scene_num)
        logger.info(f"Discovered and sorted {len(sorted_scenes)} scenes: {[p.name for p in sorted_scenes]}")

        # 2. Probe total durations and specs
        total_duration = 0.0
        for s in sorted_scenes:
            total_duration += self._get_video_duration(s)

        # Build settings
        from config import CONFIG
        resolution = CONFIG.video_generation.resolution
        fps = CONFIG.video_generation.fps

        start_time = time.time()
        final_movie_path = self.output_dir / "final_movie.mp4"
        concat_list_path = self.output_dir / "concat_list.txt"

        try:
            # 3. Write concat file list
            absolute_paths = [str(p.resolve()) for p in sorted_scenes]
            self.writer.write_concat_list("concat_list.txt", absolute_paths)

            # 4. Invoke FFmpeg concat demuxer
            # -c copy copies audio and video stream packets directly without re-encoding to preserve quality and speed
            cmd = [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(concat_list_path), "-c", "copy", str(final_movie_path)
            ]

            logger.info(f"Running FFmpeg concat command: {' '.join(cmd)}")
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            if result.returncode != 0:
                error_msg = result.stderr.decode("utf-8", errors="replace")
                logger.error(f"FFmpeg concat failed: {error_msg}")
                raise RuntimeError(f"FFmpeg concat failed: {error_msg}")

            build_duration = time.time() - start_time

            # Clean up temp concat list file
            if concat_list_path.exists():
                try:
                    concat_list_path.unlink()
                except Exception:
                    pass

            # 5. Build Metadata card
            timestamp_str = datetime.utcnow().isoformat() + "Z"
            meta = MovieMetadata(
                project_id=production_package.project.id,
                number_of_scenes=len(sorted_scenes),
                total_duration=total_duration,
                resolution=resolution,
                fps=fps,
                codec="h264/aac",
                output_path=str(final_movie_path.resolve()),
                assembly_time=build_duration,
                timestamp=timestamp_str
            )

            # Save movie metadata
            json_path = self.writer.write_metadata("movie_metadata.json", meta)

            # 6. Validate outputs
            self.validator.validate(
                movie_path=final_movie_path,
                metadata_path=json_path,
                expected_scene_count=len(sorted_scenes),
                expected_total_duration=total_duration
            )

            movie_asset = MovieAsset(
                file_path=str(final_movie_path),
                duration=total_duration,
                resolution=resolution,
                fps=fps
            )

            logger.info("Final Movie build completed successfully.")
            return MoviePackage(movie=movie_asset, metadata=meta)

        except Exception as e:
            logger.error(f"Final Movie build crashed: {e}")
            raise RuntimeError(f"Movie compilation crashed: {e}") from e

    def _get_video_duration(self, video_path: Path) -> float:
        """Probes video clip duration using ffprobe."""
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(result.stdout.strip())
