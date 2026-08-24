import time
import logging
from abc import ABC, abstractmethod
from pathlib import Path
import sys

logger = logging.getLogger(__name__)

class ImageProvider(ABC):
    """Abstract interface for visual image generation providers."""

    @abstractmethod
    def generate_image(self, prompt: str, negative_prompt: str, resolution: str, **kwargs) -> bytes:
        """Sends generation request to the provider model API and returns raw image bytes.

        Args:
            prompt: Text describing visual scene elements.
            negative_prompt: Text describing elements to exclude.
            resolution: Dimensions, e.g. "1920x1080".

        Returns:
            bytes: Raw image file bytes (typically PNG).
        """
        pass

    @abstractmethod
    def validate_image(self, image_bytes: bytes) -> bool:
        """Validates that the raw bytes represent a readable, uncorrupted image."""
        pass


class GeminiImageProvider(ImageProvider):
    """Concrete ImageProvider calling the Google Gemini/Imagen API, with Pillow rendering fallback."""

    def __init__(self, api_key: str | None = None, model_name: str | None = None):
        from config import CONFIG
        self.api_key = api_key or CONFIG.api.gemini_api_key
        self.model_name = model_name or CONFIG.image_generation.model

    def generate_image(self, prompt: str, negative_prompt: str, resolution: str, **kwargs) -> bytes:
        """Requests image generation using Google GenAI SDK generate_content API, falls back to PIL on failure."""
        
        # Check if api key exists
        if not self.api_key or not self.api_key.strip():
            logger.warning("Gemini API key is not configured. Falling back to Pillow image synthesis.")
            return self._synthesize_fallback_image(prompt, resolution)

        # Determine SDK version
        sdk_version = "Unknown"
        try:
            import importlib.metadata
            sdk_version = importlib.metadata.version("google-genai")
        except Exception:
            pass

        # Log parameters
        logger.info("=" * 60)
        logger.info("GEMINI IMAGE API DIAGNOSTIC REQUEST")
        logger.info("=" * 60)
        logger.info(f"Model Name: {self.model_name}")
        logger.info(f"Prompt: {prompt}")
        logger.info(f"Resolution: {resolution}")
        logger.info(f"SDK Version: {sdk_version}")
        logger.info(f"API Version Configured: {getattr(self, 'api_version', 'v1beta')}")
        logger.info("=" * 60)

        start_time = time.time()
        logger.info(f"Request started at relative time: {start_time}")

        try:
            from google import genai
            from google.genai.types import GenerateContentConfig, Modality

            logger.info("Creating genai.Client...")
            client = genai.Client(api_key=self.api_key)
            img_bytes = None

            # 1. Try Imagen generate_images API if model is an imagen variant
            if "imagen" in self.model_name.lower():
                logger.info(f"Sending generate_images call with model: {self.model_name}...")
                try:
                    aspect_ratio = "16:9"
                    if "1:1" in resolution:
                        aspect_ratio = "1:1"
                    elif "9:16" in resolution:
                        aspect_ratio = "9:16"
                    elif "4:3" in resolution:
                        aspect_ratio = "4:3"
                    elif "3:4" in resolution:
                        aspect_ratio = "3:4"

                    response = client.models.generate_images(
                        model=self.model_name,
                        prompt=prompt,
                        config={
                            "number_of_images": 1,
                            "output_mime_type": "image/png",
                            "aspect_ratio": aspect_ratio,
                            "person_generation": "ALLOW_ADULT",
                        }
                    )
                    if response.generated_images:
                        img_bytes = response.generated_images[0].image.image_bytes
                except Exception as imagen_err:
                    logger.warning(f"Imagen generate_images failed: {imagen_err}. Trying generate_content...")

            # 2. Try generate_content with Modality.IMAGE if img_bytes not yet obtained
            if not img_bytes:
                logger.info(f"Sending generate_content call with model: {self.model_name}...")
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=GenerateContentConfig(
                        response_modalities=[Modality.IMAGE],
                    ),
                )
                if response.candidates and response.candidates[0].content and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if part.inline_data:
                            img_bytes = part.inline_data.data
                            break

            end_time = time.time()
            logger.info(f"Request finished at: {end_time}. Duration: {end_time - start_time:.4f}s")

            if not img_bytes:
                raise RuntimeError("No image bytes returned in API response.")

            logger.info("Successfully received generated image from Google GenAI API.")
            return img_bytes

        except Exception as e:
            from google.genai import errors
            import httpx
            
            end_time = time.time()
            logger.error(f"Request failed at: {end_time}. Duration: {end_time - start_time:.4f}s")
            
            # Extract HTTP Status Code and Response Body for troubleshooting logs
            status_code = getattr(e, "code", None) or getattr(e, "status_code", None)
            response_body = getattr(e, "message", None)
            if not response_body and hasattr(e, "response") and getattr(e.response, "text", None):
                response_body = e.response.text
                
            logger.error("=" * 60)
            logger.error("API REQUEST EXCEPTION ENCOUNTERED")
            logger.error("=" * 60)
            logger.error(f"Exception Type: {type(e)}")
            logger.error(f"Exception Message: {e}")
            logger.error(f"HTTP Status Code: {status_code}")
            logger.error(f"Response Body: {response_body}")
            
            import traceback
            logger.error("Complete Exception Traceback:")
            logger.error(traceback.format_exc())
            logger.error("=" * 60)
            
            # Check if this is an expected API, network, or server exception
            expected_exceptions = (
                errors.APIError,
                httpx.HTTPError,
                ConnectionError,
                TimeoutError
            )
            if isinstance(e, expected_exceptions):
                logger.warning(
                    f"Expected API/Network error encountered: {e}. "
                    f"Falling back to local high-quality PIL image synthesis."
                )
                return self._synthesize_fallback_image(prompt, resolution)
            
            # Unexpected exception (e.g. program logic error) should bubble up
            logger.error("Unexpected non-network/non-API error. Bypassing fallback to alert development.")
            raise e

    def validate_image(self, image_bytes: bytes) -> bool:
        """Validates that bytes represent a valid uncorrupted PNG image."""
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            return True
        except Exception as e:
            logger.error(f"Image validation failed: {e}")
            return False

    def _synthesize_fallback_image(self, prompt: str, resolution: str) -> bytes:
        """Generates a high-quality stylized colored PNG visual card using Pillow as a robust local fallback."""
        from PIL import Image, ImageDraw, ImageFont
        import io
        import random

        # Parse width and height from resolution string
        width, height = 1920, 1080
        if "x" in resolution:
            try:
                width, height = map(int, resolution.split("x"))
            except ValueError:
                pass

        # Create stylized gradient/background card
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        # Generate a nice random colorful background color
        r1, g1, b1 = random.randint(20, 80), random.randint(20, 80), random.randint(80, 150)
        r2, g2, b2 = random.randint(80, 150), random.randint(20, 80), random.randint(20, 80)

        for y in range(height):
            # linear interpolation gradient
            ratio = y / height
            r = int(r1 * (1 - ratio) + r2 * ratio)
            g = int(g1 * (1 - ratio) + g2 * ratio)
            b = int(b1 * (1 - ratio) + b2 * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # Add stylized overlay details
        draw.rectangle([int(width * 0.1), int(height * 0.1), int(width * 0.9), int(height * 0.9)], outline=(255, 255, 255), width=6)
        
        # Draw some basic shapes to represent visual continuity elements
        draw.polygon(
            [(int(width * 0.2), int(height * 0.8)), 
             (int(width * 0.5), int(height * 0.3)), 
             (int(width * 0.8), int(height * 0.8))], 
            fill=(r2, g1, b2), 
            outline=(255, 255, 255)
        )

        # Draw sun
        draw.ellipse(
            [int(width * 0.7), int(height * 0.2), 
             int(width * 0.85), int(height * 0.45)], 
            fill=(255, 223, 0)
        )

        # Output to buffer
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
