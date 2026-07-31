import re
from typing import Any, Dict
from exceptions import PromptError

class PromptRenderer:
    """Renders prompt templates by substituting variable placeholders."""

    def render(self, template: str, variables: Dict[str, Any]) -> str:
        """Replaces double-bracket variables in format {{var}} with actual string values.

        Args:
            template: The raw prompt template string.
            variables: Data dictionary matching template placeholders.

        Returns:
            str: The rendered prompt.

        Raises:
            PromptError: If variables present in template are missing from the replacement map.
        """
        # Find all brackets placeholders matching {{name}}
        placeholders = re.findall(r'\{\{([^}]+)\}\}', template)
        
        rendered_prompt = template
        for placeholder in placeholders:
            var_name = placeholder.strip()
            if var_name not in variables:
                raise PromptError(f"Missing replacement value for template variable: {var_name}")
            
            value = str(variables[var_name])
            rendered_prompt = rendered_prompt.replace(f"{{{{{placeholder}}}}}", value)

        return rendered_prompt
