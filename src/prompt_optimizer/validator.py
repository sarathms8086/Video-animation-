import logging
from typing import List
from models import OptimizedPromptPackage, ProductionPackage, PromptType

logger = logging.getLogger(__name__)

class PromptOptimizerValidationError(ValueError):
    """Exception raised when optimized prompt package validation fails."""
    pass

class PromptOptimizerValidator:
    """Validates the generated OptimizedPromptPackage output structure and quality rules."""

    def validate(self, opt_package: OptimizedPromptPackage, production_package: ProductionPackage) -> None:
        """Enforces quality gates on the OptimizedPromptPackage.

        Raises:
            PromptOptimizerValidationError: If validation fails.
        """
        if not opt_package.optimized_files:
            raise PromptOptimizerValidationError("Optimized prompt files list is empty.")

        if not opt_package.negative_prompt or not opt_package.negative_prompt.strip():
            raise PromptOptimizerValidationError("Negative prompt is empty or missing.")

        # Gather expected characters names
        expected_character_names = [c.name for c in production_package.project.characters]
        
        # Verify Visual Bible style rendering style keyword
        rendering_style = "watercolor"
        if production_package.project.visual_bible and production_package.project.visual_bible.style_guide:
            rendering_style = production_package.project.visual_bible.style_guide.rendering_style or rendering_style
            
        rendering_style_words = [w.lower() for w in rendering_style.split()]

        for opt_f in opt_package.optimized_files:
            content = opt_f.content
            if not content or not content.strip():
                raise PromptOptimizerValidationError(f"Optimized prompt file '{opt_f.name}' has empty content.")

            # Validate basic markdown headers are present (valid markdown structure)
            clean_content = content.strip()
            if clean_content.startswith("```"):
                lines = clean_content.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                clean_content = "\n".join(lines).strip()

            if not clean_content.startswith("#"):
                raise PromptOptimizerValidationError(f"Optimized prompt file '{opt_f.name}' has invalid markdown header structure.")

            # Preserve character names
            orig_file = None
            for f in opt_package.files:
                if f.name == opt_f.original_name:
                    orig_file = f
                    break
            
            if orig_file:
                for char_name in expected_character_names:
                    if char_name.lower() in orig_file.content.lower():
                        if char_name.lower() not in content.lower():
                            raise PromptOptimizerValidationError(
                                f"Character name '{char_name}' was lost during optimization of '{opt_f.name}'."
                            )

            # Check that Visual Bible rendering style is referenced in scene and character prompts
            if opt_f.prompt_type in (PromptType.SCENE, PromptType.CHARACTER):
                if not any(w in content.lower() for w in rendering_style_words):
                    raise PromptOptimizerValidationError(
                        f"Optimized prompt '{opt_f.name}' does not reference the Visual Bible rendering style: '{rendering_style}'."
                    )

        logger.info("OptimizedPromptPackage quality validations passed successfully.")
