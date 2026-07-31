class AIPipelineError(Exception):
    """Base exception class for all AI Pipeline errors."""
    pass

class AIProviderError(AIPipelineError):
    """Raised when the underlying AI provider client fails or times out."""
    pass

class PromptError(AIPipelineError):
    """Raised when a prompt template fails to load or render."""
    pass

class ValidationError(AIPipelineError):
    """Raised when the response fails Pydantic schema validation."""
    pass

class ParsingError(AIPipelineError):
    """Raised when the response text fails structural parsing (e.g. invalid JSON)."""
    pass

class RetryExceededError(AIPipelineError):
    """Raised when the retry execution limits are exceeded."""
    pass
