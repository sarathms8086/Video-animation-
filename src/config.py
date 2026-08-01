import json
import os
import sys
import logging
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables from .env file at startup
load_dotenv(override=True)

logger = logging.getLogger(__name__)

class ConfigurationError(ValueError):
    """Exception raised when credentials or config validation fails."""
    pass

class ApiKeysConfig(BaseModel):
    """API keys configuration."""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""

class PathsConfig(BaseModel):
    """Directory paths configurations."""
    data_dir: Path = Path("data")
    output_dir: Path = Path("data/output")
    videos_dir: Path = Path("data/videos")
    subtitles_dir: Path = Path("data/subtitles")
    transcripts_dir: Path = Path("data/transcripts")
    markdown_dir: Path = Path("data/markdown")
    characters_dir: Path = Path("data/characters")

class AIEngineConfig(BaseModel):
    """Configuration settings for the generic AI Execution Engine."""
    provider: str = "gemini"
    model: str = "gemini-1.5-flash"
    temperature: float = 0.1
    max_tokens: int = 4000
    timeout: float = 30.0
    retry_attempts: int = 3

class RetryConfig(BaseModel):
    """Configuration settings for retries, backoff, and failovers."""
    enabled: bool = True
    max_attempts: int = 4
    backoff: List[float] = [2.0, 5.0, 10.0, 20.0]
    enable_jitter: bool = True
    enable_model_failover: bool = True

class VideoGenerationConfig(BaseModel):
    """Configuration settings for video generation."""
    video_provider: str = "gemini"
    video_model: str = "veo-2.0-generate"
    default_duration: float = 5.0
    fps: int = 30
    resolution: str = "1920x1080"
    retry_count: int = 3

class ImageGenerationConfig(BaseModel):
    """Configuration settings for image generation."""
    provider: str = "gemini"
    model: str = "gemini-3.1-flash-image"
    resolution: str = "1920x1080"
    retries: int = 3
    timeout: float = 30.0

class AppConfig(BaseModel):
    """Top-level application settings schema."""
    api: ApiKeysConfig = Field(default_factory=ApiKeysConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    default_model: str = "gemini"
    ai_engine: AIEngineConfig = Field(default_factory=AIEngineConfig)
    retry: RetryConfig = Field(default_factory=RetryConfig)
    video_generation: VideoGenerationConfig = Field(default_factory=VideoGenerationConfig)
    image_generation: ImageGenerationConfig = Field(default_factory=ImageGenerationConfig)

def validate_config(config: AppConfig) -> None:
    """Validates the selected provider, required credentials, and model settings.

    Args:
        config: Loaded AppConfig settings.

    Raises:
        ConfigurationError: If chosen provider is unsupported or required credentials are missing.
    """
    provider = config.ai_engine.provider.lower()
    supported = ("gemini", "openai", "claude", "anthropic")
    
    if provider not in supported:
        raise ConfigurationError(f"Unsupported AI provider: {provider}")

    if not config.ai_engine.model or not config.ai_engine.model.strip():
        raise ConfigurationError(f"AI model name cannot be empty for provider: {provider}")

    # Enforce provider specific credentials checks
    if provider == "gemini":
        if not config.api.gemini_api_key or not config.api.gemini_api_key.strip():
            raise ConfigurationError(
                "Gemini API key not found. Please configure GEMINI_API_KEY in your .env file."
            )
    elif provider == "openai":
        if not config.api.openai_api_key or not config.api.openai_api_key.strip():
            raise ConfigurationError(
                "OpenAI API key not found. Please configure OPENAI_API_KEY in your .env file."
            )
    elif provider in ("claude", "anthropic"):
        if not config.api.anthropic_api_key or not config.api.anthropic_api_key.strip():
            raise ConfigurationError(
                "Anthropic API key not found. Please configure ANTHROPIC_API_KEY in your .env file."
            )

def load_config(config_path: Path | None = None) -> AppConfig:
    """Loads configuration settings from environment variables and json file.

    Args:
        config_path: Path to settings.json config file.

    Returns:
        AppConfig: Validated application configuration settings.
    """
    # 1. Fallback to baseline default schemas
    config = AppConfig()

    # 2. Overlay values from settings.json if present
    if config_path is None:
        project_root = Path(__file__).resolve().parent.parent
        config_path = project_root / "config" / "settings.json"

    if config_path.exists():
        try:
            with config_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            # Use data to overlay values on model
            config = AppConfig(**data)
        except Exception as e:
            # Non-blocking, fallback to schemas default config
            pass

    # 3. Environment variables take highest precedence
    openai_key = os.getenv("OPENAI_API_KEY", "")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    
    if openai_key:
        config.api.openai_api_key = openai_key
    if anthropic_key:
        config.api.anthropic_api_key = anthropic_key
    if gemini_key:
        config.api.gemini_api_key = gemini_key

    env_provider = os.getenv("AI_PROVIDER", "")
    env_model = os.getenv("AI_MODEL", "")
    env_image_model = os.getenv("IMAGE_MODEL", "")

    if env_provider:
        config.ai_engine.provider = env_provider
        config.default_model = env_provider
    if env_model:
        config.ai_engine.model = env_model
    if env_image_model:
        config.image_generation.model = env_image_model

    return config

# Application-wide global configuration settings
CONFIG = load_config()

# Validate CONFIG on startup only when not running unit tests
is_testing = "pytest" in sys.modules or "unittest" in sys.modules
if not is_testing:
    validate_config(CONFIG)
    logger.info("Configuration loaded successfully.")
    logger.info(f"Provider: {CONFIG.ai_engine.provider}")
    logger.info(f"Model: {CONFIG.ai_engine.model}")
