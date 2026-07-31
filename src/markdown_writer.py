from pathlib import Path
from models import Story

class MarkdownWriter:
    """Interface placeholder responsible for exporting stories and scenes to Markdown format files."""

    def write(self, story: Story, output_path: Path | str) -> Path:
        """Writes structural story models to an elegant markdown document.

        Args:
            story: Validated Story dataset.
            output_path: Target save path.

        Returns:
            Path: The resolved file location.
        """
        raise NotImplementedError("MarkdownWriter.write is not yet implemented.")
