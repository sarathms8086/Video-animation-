import json
import logging
from pathlib import Path
from pydantic import ValidationError
from ai_provider import AIProvider
from models import Story

# Configure logging for the Story Analyzer
logger = logging.getLogger(__name__)

class StoryAnalyzerError(Exception):
    """Base exception class for StoryAnalyzer errors."""
    pass

class MissingTranscriptError(StoryAnalyzerError):
    """Exception raised when the input transcript text is missing or empty."""
    pass

class PromptNotFoundError(StoryAnalyzerError):
    """Exception raised when the prompt template markdown file cannot be found."""
    pass

class ProviderFailureError(StoryAnalyzerError):
    """Exception raised when the AI Provider fails to generate a valid response (timeout, validation error, etc.)."""
    pass

class StoryAnalyzer:
    """Module responsible for extracting structured story analyses from clean transcripts using AIProvider."""

    def __init__(self, ai_provider: AIProvider, prompt_path: Path | str | None = None):
        """Initializes the StoryAnalyzer.

        Args:
            ai_provider: Instance of AIProvider interface class.
            prompt_path: Custom path to story_analysis.md. Defaults to project prompts directory.
        """
        self.ai_provider = ai_provider
        
        if prompt_path is None:
            # Resolve prompts/story_analysis.md relative to src/.. parent directory
            project_root = Path(__file__).resolve().parent.parent
            self.prompt_path = project_root / "prompts" / "story_analysis.md"
        else:
            self.prompt_path = Path(prompt_path)

    def analyze(self, transcript_text: str) -> Story:
        """Analyzes transcript text and returns a validated Story object.

        Args:
            transcript_text: Prepared story transcript text.

        Returns:
            Story: Validated Pydantic Story object.

        Raises:
            MissingTranscriptError: If transcript_text is blank or empty.
            PromptNotFoundError: If story_analysis.md prompt file is missing.
            ProviderFailureError: If provider fails to generate, time out, or validate output.
        """
        if not transcript_text or not transcript_text.strip():
            logger.error("Story analysis aborted: transcript text is empty.")
            raise MissingTranscriptError("The story transcript cannot be empty.")

        if not self.prompt_path.exists():
            logger.error(f"Story analysis aborted: prompt file not found at {self.prompt_path}")
            raise PromptNotFoundError(f"Prompt template file not found at: {self.prompt_path}")

        try:
            with self.prompt_path.open("r", encoding="utf-8") as f:
                prompt_template = f.read()
        except Exception as e:
            logger.error(f"Story analysis aborted: failed to read prompt template: {e}")
            raise StoryAnalyzerError(f"Failed to load prompt template: {e}")

        # Inject transcript into the prompt template
        prompt = prompt_template.format(transcript=transcript_text)
        
        system_instruction = (
            "You are a children's story analyzer. Extract story details, objectives, themes, and characters into structured Story schemas."
        )

        logger.info("Executing story analysis request through configured AI provider...")

        try:
            story = self.ai_provider.generate_structured_output(
                prompt=prompt,
                response_model=Story,
                system_instruction=system_instruction,
                temperature=0.1
            )
            logger.info("Story analysis executed successfully.")
            return story

        except ValidationError as val_err:
            logger.error(f"Story analysis failed: response data validation error: {val_err}")
            raise ProviderFailureError(f"AI response did not validate against Story schema: {val_err}") from val_err
        except json.JSONDecodeError as json_err:
            logger.error(f"Story analysis failed: response is not valid JSON: {json_err}")
            raise ProviderFailureError(f"AI response is not valid JSON: {json_err}") from json_err
        except Exception as e:
            logger.error(f"Story analysis failed: AI provider error: {e}")
            raise ProviderFailureError(f"AI provider failed to generate story analysis: {e}") from e
