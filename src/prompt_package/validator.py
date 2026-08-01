import logging
from typing import Set
from models import PromptPackage, PromptType

logger = logging.getLogger(__name__)

class PromptPackageValidationError(ValueError):
    """Exception raised when prompt package validation fails."""
    pass

class PromptPackageValidator:
    """Validates structure, uniqueness, and consistency of the generated PromptPackage."""

    def validate(self, prompt_package: PromptPackage) -> None:
        """Runs checks on the PromptPackage.

        Raises:
            PromptPackageValidationError: If validation fails.
        """
        if not prompt_package.files:
            raise PromptPackageValidationError("Prompt package is empty (no files generated).")

        seen_types = set()
        seen_scene_prompts = set()
        scene_count = 0

        for f in prompt_package.files:
            if not f.content or not f.content.strip():
                raise PromptPackageValidationError(f"Prompt file '{f.name}' has empty content.")
            
            seen_types.add(f.prompt_type)

            if f.prompt_type == PromptType.SCENE:
                scene_count += 1
                # Check uniqueness of scene prompts to avoid duplicates
                if f.content in seen_scene_prompts:
                    raise PromptPackageValidationError(
                        f"Duplicate scene prompt content detected in '{f.name}'."
                    )
                seen_scene_prompts.add(f.content)

        # Enforce required files presence
        if PromptType.CHARACTER not in seen_types:
            raise PromptPackageValidationError("Missing required character prompt reference file.")

        if PromptType.THUMBNAIL not in seen_types:
            raise PromptPackageValidationError("Missing required thumbnail prompt file.")

        if PromptType.NARRATION not in seen_types:
            raise PromptPackageValidationError("Missing required narration prompt file.")

        if scene_count == 0:
            raise PromptPackageValidationError("No scene prompts found in the package.")

        logger.info(
            f"PromptPackage validation passed successfully. "
            f"Scenes: {scene_count}, Required files present."
        )
