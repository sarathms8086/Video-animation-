import logging
import time
from typing import List
from models import Project, Scene, SceneList
from ai import AIEngine

logger = logging.getLogger(__name__)

class SceneGeneratorError(Exception):
    """Exception raised when SceneGenerator fails."""
    pass

class SceneGenerator:
    """Scene Generation Engine responsible for expanding a StoryPlan into detailed chronological Scene objects."""

    def __init__(self, ai_engine: AIEngine):
        """Initializes the SceneGenerator.

        Args:
            ai_engine: Injected instance of generic AIEngine.
        """
        self.ai_engine = ai_engine

    def generate(self, project: Project) -> List[Scene]:
        """Expands the project story plan outlines into a sequence of detailed validated Scenes.

        Args:
            project: Root Project context containing story, characters, and story_plan.

        Returns:
            List[Scene]: Chronological scenes list generated.

        Raises:
            SceneGeneratorError: If outlines are missing, validation fails, or completions error.
        """
        if not project.story:
            logger.error("Scene generation failed: Project contains no story metadata.")
            raise SceneGeneratorError("Project must contain story metadata before scene generation.")

        if not project.story_plan:
            logger.error("Scene generation failed: Project contains no production story plan outlines.")
            raise SceneGeneratorError("Project must contain a story plan before scene generation.")

        story_info = (
            f"Title: {project.story.title}\n"
            f"Summary: {project.story.summary}\n"
            f"Moral: {project.story.moral}\n"
            f"Tone: {project.story.tone}\n"
            f"Setting: {project.story.setting}"
        )

        # Build Character Bible summary details
        char_details = []
        for char in project.characters:
            char_desc = (
                f"- Name: {char.name} ({char.role}, {char.species})\n"
                f"  Personality: {char.personality}\n"
                f"  Clothing: {char.clothing}\n"
            )
            if char.appearance:
                char_desc += (
                    f"  Visuals: Head={char.appearance.head}, Body={char.appearance.body}, "
                    f"Tail={char.appearance.tail}, Fur={char.appearance.fur_color}, Texture={char.appearance.texture}\n"
                )
            char_details.append(char_desc)
        character_info = "\n".join(char_details) if char_details else "No characters registered in Character Bible."

        # Build StoryPlan outlines summary
        outline_details = []
        for outline in project.story_plan.scene_outline:
            outline_desc = (
                f"Scene #{outline.scene_number}: {outline.title}\n"
                f"  Purpose: {outline.purpose}\n"
                f"  Summary: {outline.summary}\n"
                f"  Involved Characters: {', '.join(outline.involved_characters)}\n"
                f"  Duration: {outline.estimated_duration}s\n"
                f"  Transition: {outline.transition_to_next}\n"
            )
            outline_details.append(outline_desc)
        story_plan_info = "\n".join(outline_details)

        variables = {
            "story_info": story_info,
            "character_info": character_info,
            "story_plan": story_plan_info
        }

        provider_name = self.ai_engine.ai_provider.__class__.__name__
        model_name = getattr(self.ai_engine.ai_provider, "model", "unknown")

        logger.info(
            f"Starting Scene Generation. Provider: {provider_name}, Model: {model_name}"
        )

        start_time = time.time()

        try:
            # Request SceneList mapping schema from AI engine
            result: SceneList = self.ai_engine.execute(
                prompt_name="scene_generation/v1",
                variables=variables,
                response_model=SceneList
            )

            scenes = result.scenes
            duration = time.time() - start_time

            logger.info(
                f"Successfully generated {len(scenes)} scenes. "
                f"Duration: {duration:.2f}s, Provider: {provider_name}"
            )

            # Store in project context
            project.scenes = scenes
            return scenes

        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                f"Scene generation failed. Duration: {duration:.2f}s, "
                f"Provider: {provider_name}. Error: {e}"
            )
            raise SceneGeneratorError(f"Scene generation failed: {e}") from e
