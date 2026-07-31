import logging
import time
from typing import Dict, Any
from models import Project, VisualBible
from ai import AIEngine

logger = logging.getLogger(__name__)

class VisualContinuityError(Exception):
    """Exception raised when VisualContinuityEngine fails."""
    pass

class VisualContinuityEngine:
    """Visual Continuity Engine responsible for generating the VisualBible master guidelines booklet."""

    def __init__(self, ai_engine: AIEngine):
        """Initializes the VisualContinuityEngine.

        Args:
            ai_engine: Injected instance of generic AIEngine.
        """
        self.ai_engine = ai_engine

    def generate_bible(self, project: Project) -> VisualBible:
        """Generates the VisualBible and saves it inside the Project state.

        Args:
            project: Root Project context containing story, characters, and scenes.

        Returns:
            VisualBible: Validated visual guidelines bible generated.

        Raises:
            VisualContinuityError: If template loading, LLM call, parsing, or validation fails.
        """
        if not project.story:
            logger.error("Visual Bible generation failed: Project has no story metadata.")
            raise VisualContinuityError("Project must contain story metadata before generating the Visual Bible.")

        story_info = f"Title: {project.story.title}\nSummary: {project.story.summary}"

        # Character Bible descriptions compile
        char_details = []
        for char in project.characters:
            char_desc = f"- Name: {char.name} ({char.role}, {char.species}): {char.personality}"
            if char.appearance:
                char_desc += (
                    f" (Head: {char.appearance.head}, Body: {char.appearance.body}, "
                    f"Tail: {char.appearance.tail}, Fur: {char.appearance.fur_color})"
                )
            char_details.append(char_desc)
        character_info = "\n".join(char_details) if char_details else "No characters registered in Character Bible."

        # Scenes details compile
        scene_details = []
        for scene in project.scenes:
            scene_desc = (
                f"Scene #{scene.sequence_number}: {scene.title}\n"
                f"  Location: {scene.location}\n"
                f"  Environment: {scene.environment}\n"
                f"  Involved Characters: {', '.join(scene.involved_characters)}\n"
                f"  Summary: {scene.summary}"
            )
            scene_details.append(scene_desc)
        scenes_info = "\n".join(scene_details) if scene_details else "No scenes registered in project yet."

        variables = {
            "story_info": story_info,
            "character_info": character_info,
            "scenes_info": scenes_info
        }

        provider_name = self.ai_engine.ai_provider.__class__.__name__
        model_name = getattr(self.ai_engine.ai_provider, "model", "unknown")

        logger.info(
            f"Starting Visual Bible Generation. Provider: {provider_name}, Model: {model_name}"
        )

        start_time = time.time()

        try:
            # Request VisualBible execution from AI Engine
            visual_bible: VisualBible = self.ai_engine.execute(
                prompt_name="visual_continuity/v1",
                variables=variables,
                response_model=VisualBible
            )

            duration = time.time() - start_time
            characters_count = len(project.characters)
            environments_count = len(visual_bible.environments)

            logger.info(
                f"Successfully generated Visual Bible. Characters Processed: {characters_count}, "
                f"Environments Processed: {environments_count}, Duration: {duration:.2f}s, "
                f"Provider: {provider_name}"
            )

            # Store in project context
            project.visual_bible = visual_bible
            return visual_bible

        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                f"Visual Bible generation failed. Duration: {duration:.2f}s, "
                f"Provider: {provider_name}. Error: {e}"
            )
            raise VisualContinuityError(f"Visual Bible generation failed: {e}") from e
