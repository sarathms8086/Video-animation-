from ai_provider import AIProvider
from models import Scene

class PromptGenerator:
    """Interface placeholder responsible for expanding standard scenes into descriptive visual prompts."""

    def __init__(self, ai_provider: AIProvider):
        self.ai_provider = ai_provider

    def generate_visual_prompt(self, scene: Scene) -> str:
        """Constructs detailed midjourney/dall-e/sd prompts from the scene contents.

        Args:
            scene: Populated Scene configuration details.

        Returns:
            str: Visual description prompt.
        """
        raise NotImplementedError("PromptGenerator.generate_visual_prompt is not yet implemented.")
