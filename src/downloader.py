import subprocess
import glob
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class YouTubeDownloader:
    """Wrapper module around yt-dlp to download subtitles/transcripts from YouTube."""

    def download_subtitles(self, url: str, output_dir: Path) -> Path:
        """Downloads English subtitles from YouTube using yt-dlp and converts them to SRT.

        Args:
            url: YouTube video URL.
            output_dir: Directory where the subtitles should be saved.

        Returns:
            Path: Path to the downloaded SRT subtitle file.

        Raises:
            RuntimeError: If download fails or no subtitle file is found.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # We output using standard title mapping template
        output_template = str(output_dir / "%(id)s.%(ext)s")
        
        cmd = [
            "yt-dlp",
            "--write-auto-subs",
            "--skip-download",
            "--sub-langs", "en",
            "--convert-subs", "srt",
            "-o", output_template,
            url
        ]
        
        logger.info(f"Running yt-dlp command to extract subtitles from: {url}")
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            logger.info("yt-dlp execution completed successfully.")
        except subprocess.CalledProcessError as e:
            logger.error(f"yt-dlp command failed. Exit code: {e.returncode}. Stderr: {e.stderr}")
            raise RuntimeError(f"Failed to download subtitles: {e.stderr}") from e

        # Search for the converted srt file in the output directory
        subtitle_files = glob.glob(str(output_dir / "*.en.srt"))
        if not subtitle_files:
            logger.error(f"No subtitle file found in directory {output_dir} matching *.en.srt pattern.")
            raise RuntimeError("Subtitle extraction failed: SRT output file was not generated.")

        # Find the most recently modified matching srt file (or first matching)
        subtitle_path = Path(subtitle_files[0])
        logger.info(f"Subtitle downloaded and mapped successfully to: {subtitle_path}")
        return subtitle_path
