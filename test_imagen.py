import traceback
import sys
from pathlib import Path

# Add src folder
src_dir = Path("D:/Video Automation/src")
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from config import CONFIG

api_key = CONFIG.api.gemini_api_key

print("=" * 60)
print("Gemini Imagen Diagnostic")
print("=" * 60)

# SDK Version
try:
    import importlib.metadata
    print("SDK Version:", importlib.metadata.version("google-genai"))
except Exception:
    print("SDK Version: Unknown")

print("API Key:", api_key[:10] + "...")
print("Model: gemini-3.1-flash-image")
print()

try:
    from google import genai
    from google.genai.types import GenerateContentConfig, Modality

    print("Creating client...")

    client = genai.Client(api_key=api_key)

    print("Client created.")
    print("Sending image generation request...")

    result = client.models.generate_content(
        model="gemini-3.1-flash-image",
        contents="A cute squirrel holding a golden acorn in a magical forest. Watercolor children's storybook illustration.",
        config=GenerateContentConfig(
            response_modalities=[Modality.IMAGE],
        )
    )

    print("API call completed.")

    img_bytes = None
    if result.candidates and result.candidates[0].content and result.candidates[0].content.parts:
        for part in result.candidates[0].content.parts:
            if part.inline_data:
                img_bytes = part.inline_data.data
                break

    if not img_bytes:
        print("No images returned in response content.")
    else:
        output = Path("imagen_test.png")
        output.write_bytes(img_bytes)

        print()
        print("SUCCESS")
        print("Saved:", output.resolve())
        print("Image Size:", len(img_bytes), "bytes")

except Exception as e:

    print()
    print("=" * 60)
    print("FULL ERROR")
    print("=" * 60)

    traceback.print_exc()