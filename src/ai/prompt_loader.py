from pathlib import Path
from exceptions import PromptError

class PromptLoader:
    """Loads prompt template files from the templates folders using pathlib."""

    def __init__(self, prompts_dir: Path | str):
        """Initializes the prompt loader.

        Args:
            prompts_dir: Path to directory housing prompt templates.
        """
        self.prompts_dir = Path(prompts_dir)
        if not self.prompts_dir.exists():
            raise PromptError(f"Prompts directory does not exist: {self.prompts_dir}")

    def load(self, name: str) -> str:
        """Loads prompt template by name. Supports expansion of .md and .txt formats.

        Args:
            name: Root name of the prompt template file.

        Returns:
            str: Content string of the template.

        Raises:
            PromptError: If template cannot be found or read.
        """
        # Search for exact file, then name.md, then name.txt
        extensions = ["", ".md", ".txt"]
        for ext in extensions:
            target_path = self.prompts_dir / f"{name}{ext}"
            if target_path.exists() and target_path.is_file():
                try:
                    with target_path.open("r", encoding="utf-8") as f:
                        return f.read()
                except Exception as e:
                    raise PromptError(f"Failed to read prompt template '{name}': {e}") from e

        raise PromptError(f"Prompt template '{name}' not found in prompts directory: {self.prompts_dir}")
