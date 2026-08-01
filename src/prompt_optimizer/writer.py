import json
import logging
from pathlib import Path
from models import OptimizedPromptPackage

logger = logging.getLogger(__name__)

class OptimizedPromptPackageWriter:
    """Serializes optimized prompt files, negative prompts, and image settings to the disk."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write(self, opt_package: OptimizedPromptPackage) -> None:
        """Writes the optimized package content to disk.

        Args:
            opt_package: The validated OptimizedPromptPackage object.
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 1. Write base prompt files
        for f in opt_package.files:
            file_path = self.output_dir / f.name
            logger.info(f"Writing base prompt file: {file_path}")
            with file_path.open("w", encoding="utf-8") as out:
                out.write(f.content)

        # 2. Write optimized prompt files
        for opt_f in opt_package.optimized_files:
            file_path = self.output_dir / opt_f.name
            logger.info(f"Writing optimized prompt file: {file_path}")
            with file_path.open("w", encoding="utf-8") as out:
                out.write(opt_f.content)

        # 3. Write negative_prompt.md
        neg_path = self.output_dir / "negative_prompt.md"
        logger.info(f"Writing negative prompt reference: {neg_path}")
        with neg_path.open("w", encoding="utf-8") as out:
            out.write(f"# Reusable Negative Prompt\n\n```\n{opt_package.negative_prompt}\n```\n")

        # 4. Write image_settings.json
        settings_path = self.output_dir / "image_settings.json"
        logger.info(f"Writing image settings metadata: {settings_path}")
        settings_data = {
            "aspect_ratio": opt_package.image_settings.aspect_ratio,
            "resolution": opt_package.image_settings.resolution,
            "style": opt_package.image_settings.style,
            "quality": opt_package.image_settings.quality
        }
        with settings_path.open("w", encoding="utf-8") as out:
            json.dump(settings_data, out, indent=2)
