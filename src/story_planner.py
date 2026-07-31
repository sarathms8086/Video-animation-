import logging
import time
from typing import Dict, Any
from models import Project, StoryPlan
from ai import AIEngine

logger = logging.getLogger(__name__)

class StoryPlannerError(Exception):
    """Exception raised when StoryPlanner fails."""
    pass

class StoryPlanner:
    """Planning engine responsible for generating structured story production plans (StoryPlan)."""

    def __init__(self, ai_engine: AIEngine):
        """Initializes the StoryPlanner.

        Args:
            ai_engine: Injected instance of generic AIEngine.
        """
        self.ai_engine = ai_engine

    def plan(self, project: Project, transcript: str) -> StoryPlan:
        """Converts story and transcript into a validated production storyboard plan.

        Args:
            project: Root Project context containing story and character bible profiles.
            transcript: Clean story transcript text.

        Returns:
            StoryPlan: Validated StoryPlan object generated.

        Raises:
            StoryPlannerError: If execution, parsing, or validation fails.
        """
        if not transcript or not transcript.strip():
            logger.error("Story planning failed: blank or empty transcript.")
            raise StoryPlannerError("The transcript text cannot be empty.")

        if not project.story:
            logger.error("Story planning failed: Project contains no story metadata.")
            raise StoryPlannerError("Project must contain story metadata before planning.")

        story_info = f"Title: {project.story.title}\nSummary: {project.story.summary}"
        
        # Compile character profiles context
        char_list = []
        for char in project.characters:
            char_desc = f"- {char.name} ({char.role}, {char.species}): {char.personality}"
            if char.appearance:
                char_desc += f". Visual appearance: {char.appearance.silhouette}, {char.appearance.fur_color} fur"
            char_list.append(char_desc)
        character_info = "\n".join(char_list) if char_list else "No character profiles registered yet."

        variables = {
            "story_info": story_info,
            "character_info": character_info,
            "transcript": transcript
        }

        provider_name = self.ai_engine.ai_provider.__class__.__name__
        model_name = getattr(self.ai_engine.ai_provider, "model", "unknown")

        logger.info(
            f"Starting story production planning. Provider: {provider_name}, Model: {model_name}"
        )

        start_time = time.time()

        try:
            # Request storyboard plan matching StoryPlan model
            story_plan: StoryPlan = self.ai_engine.execute(
                prompt_name="story_planning/v1",
                variables=variables,
                response_model=StoryPlan
            )

            duration = time.time() - start_time

            logger.info(
                f"Successfully generated StoryPlan. Scenes: {story_plan.estimated_scene_count}, "
                f"Pacing: {story_plan.pacing}, Est. Duration: {story_plan.estimated_duration}s. "
                f"Duration: {duration:.2f}s, Provider: {provider_name}"
            )

            # Store in Project context
            project.story_plan = story_plan
            return story_plan

        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                f"Story planning failed. Duration: {duration:.2f}s, "
                f"Provider: {provider_name}. Error: {e}"
            )
            raise StoryPlannerError(f"Story planning failed: {e}") from e
