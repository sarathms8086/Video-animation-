import logging
import time
from typing import List
from models import Project, Character, CharacterList
from ai import AIEngine

logger = logging.getLogger(__name__)

class CharacterGeneratorError(Exception):
    """Exception raised when CharacterBibleGenerator fails."""
    pass

class CharacterBibleGenerator:
    """Generates the Character Bible (consistent, reusable, structured description of every character)."""

    def __init__(self, ai_engine: AIEngine):
        """Initializes the CharacterBibleGenerator.

        Args:
            ai_engine: Injected instance of generic AIEngine.
        """
        self.ai_engine = ai_engine

    def generate(self, project: Project, transcript: str) -> List[Character]:
        """Extracts characters from a transcript, updates project.characters, and returns them.

        Args:
            project: Root Project context containing story info.
            transcript: Raw cleaned transcript text.

        Returns:
            List[Character]: Validated Character models extracted.

        Raises:
            CharacterGeneratorError: If template loading, LLM call, parsing, or validation fails.
        """
        if not transcript or not transcript.strip():
            logger.error("Character Bible extraction failed: blank or empty transcript.")
            raise CharacterGeneratorError("The transcript text cannot be empty.")

        if not project.story:
            logger.error("Character Bible extraction failed: Project contains no story metadata.")
            raise CharacterGeneratorError("Project must contain validated story metadata before character extraction.")

        story_info = f"Title: {project.story.title}\nSummary: {project.story.summary}"
        
        variables = {
            "story_info": story_info,
            "transcript": transcript
        }

        provider_name = self.ai_engine.ai_provider.__class__.__name__
        model_name = getattr(self.ai_engine.ai_provider, "model", "unknown")

        logger.info(
            f"Starting character bible generation. Provider: {provider_name}, Model: {model_name}"
        )
        
        start_time = time.time()

        try:
            # Request array completion mapped to CharacterList model
            result: CharacterList = self.ai_engine.execute(
                prompt_name="character_extraction/v1",
                variables=variables,
                response_model=CharacterList
            )

            characters = result.characters
            duration = time.time() - start_time

            logger.info(
                f"Successfully extracted {len(characters)} characters. "
                f"Duration: {duration:.2f}s, Provider: {provider_name}"
            )

            # Store in Project root registry
            project.characters = characters
            return characters

        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                f"Character Bible generation failed. Duration: {duration:.2f}s, "
                f"Provider: {provider_name}. Error: {e}"
            )
            raise CharacterGeneratorError(f"Character Bible generation failed: {e}") from e

# Alias for backwards compatibility with earlier stage task imports
CharacterExtractor = CharacterBibleGenerator
