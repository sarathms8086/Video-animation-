import json
import re
from abc import ABC, abstractmethod
from typing import Any
from exceptions import ParsingError

class ResponseParser(ABC):
    """Abstract base class representing LLM outputs parsing logic."""

    @abstractmethod
    def parse(self, text: str) -> Any:
        """Parses model response text into Python primitives.

        Args:
            text: Raw string response text from the LLM provider.

        Returns:
            Any: Parsed python primitives (dict, list, or string).

        Raises:
            ParsingError: If structural validation/formatting parse fails.
        """
        pass

class JSONResponseParser(ResponseParser):
    """Parses text containing JSON (including markdown blocks) into Python dictionaries."""

    def parse(self, text: str) -> Any:
        if not text or not text.strip():
            raise ParsingError("Empty response text content received.")

        cleaned = text.strip()
        
        # Strip outer markdown blocks if output is wrapped like ```json ... ```
        if cleaned.startswith("```"):
            match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', cleaned)
            if match:
                cleaned = match.group(1).strip()
            else:
                cleaned = cleaned.strip("`").strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ParsingError(f"Failed to parse JSON response content: {e}. Raw input: {text}") from e
