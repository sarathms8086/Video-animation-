import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
import sys

# Ensure src/ and src/ai/ are in the import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
ai_dir = src_dir / "ai"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from exceptions import RetryExceededError
from ai_provider import GeminiProvider, ResilientAIProvider
from ai.engine import ExecutionEngine
from ai.metrics import METRICS


@pytest.fixture
def mock_registry():
    with patch("providers.model_registry.GeminiModelRegistry") as mock_registry_cls:
        mock_reg_inst = MagicMock()
        mock_registry_cls.return_value = mock_reg_inst
        # Registry returns these available models
        mock_reg_inst.list_models.return_value = [
            "gemini-3.5-flash",
            "gemini-3-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash"
        ]
        yield mock_reg_inst


def test_model_failover_success(mock_registry):
    """Verifies that model failover switches to fallback models when first one fails, and succeeds."""
    mock_registry.list_models.return_value = ["gemini-3.5-flash", "gemini-3-flash"]
    METRICS.reset()
    
    # Configure mock provider
    raw_provider = MagicMock(spec=GeminiProvider)
    raw_provider.model = "gemini-3.5-flash"
    raw_provider.__class__.__name__ = "GeminiProvider"
    
    # We track calls to generate_text
    calls = []
    
    def generate_text_side_effect(prompt, **kwargs):
        # We check which model was active during the call
        current_model = raw_provider.model
        calls.append(current_model)
        
        if current_model == "gemini-3.5-flash":
            # Fails on the first model (will exhaust its attempts)
            raise RuntimeError("API Error: 503 Service Unavailable")
        elif current_model == "gemini-3-flash":
            # Succeeds on the fallback model
            return "Fallback Response Text"
        
        raise ValueError("Invalid model flow")
        
    raw_provider.generate_text.side_effect = generate_text_side_effect
    
    # Use ExecutionEngine with 2 max attempts per model to speed up test
    execution_engine = ExecutionEngine()
    
    with patch("ai.retry.CONFIG.retry.max_attempts", 2), \
         patch("ai.retry.CONFIG.retry.backoff", [0.01]):
        
        resilient_provider = ResilientAIProvider(raw_provider, execution_engine)
        result = resilient_provider.generate_text("Hi")
        
        assert result == "Fallback Response Text"
        # Calls should have been:
        # 1. gemini-3.5-flash (attempt 1)
        # 2. gemini-3.5-flash (attempt 2)
        # -> exhausted gemini-3.5-flash, switches to gemini-3-flash
        # 3. gemini-3-flash (attempt 1) -> Success!
        assert calls == ["gemini-3.5-flash", "gemini-3.5-flash", "gemini-3-flash"]
        
        # Verify metrics recorded correctly
        assert METRICS.total_provider_switches == 1
        assert METRICS.final_model == "gemini-3-flash"
        assert METRICS.final_provider == "GeminiProvider"


def test_model_failover_exhaustion_raises(mock_registry):
    """Verifies that model failover raises the last exception if all fallback models fail."""
    METRICS.reset()
    
    raw_provider = MagicMock(spec=GeminiProvider)
    raw_provider.model = "gemini-3.5-flash"
    raw_provider.__class__.__name__ = "GeminiProvider"
    
    calls = []
    
    def generate_text_side_effect(prompt, **kwargs):
        calls.append(raw_provider.model)
        raise RuntimeError("API Error: 503 Service Unavailable")
        
    raw_provider.generate_text.side_effect = generate_text_side_effect
    
    execution_engine = ExecutionEngine()
    
    with patch("ai.retry.CONFIG.retry.max_attempts", 2), \
         patch("ai.retry.CONFIG.retry.backoff", [0.01]):
         
        resilient_provider = ResilientAIProvider(raw_provider, execution_engine)
        
        with pytest.raises(RetryExceededError):
            resilient_provider.generate_text("Hi")
            
        # Should try:
        # - gemini-3.5-flash (2 attempts)
        # - gemini-2.0-flash (2 attempts) - sorted highest priority in failover
        # - gemini-3-flash (2 attempts)
        # - gemini-2.5-pro (2 attempts)
        # total 8 calls
        assert len(calls) == 8
        assert METRICS.total_provider_switches == 3  # Switched 3 times
