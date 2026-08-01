import logging
from pathlib import Path
from models import PromptPackage

logger = logging.getLogger(__name__)

class PromptPackageWriter:
    """Writes prompt markdown files to output/prompts/ directory."""

    def __init__(self, output_dir: Path | str):
        self.output_dir = Path(output_dir)

    def write(self, prompt_package: PromptPackage) -> None:
        """Writes all files in a PromptPackage to disk."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        for f in prompt_package.files:
            file_path = self.output_dir / f.name
            logger.info(f"Writing prompt file to: {file_path}")
            try:
                with file_path.open("w", encoding="utf-8") as out:
                    out.write(f.content)
            except Exception as e:
                logger.error(f"Failed to write prompt file {f.name}: {e}")
                raise IOError(f"Could not write prompt file {f.name}: {e}") from e
