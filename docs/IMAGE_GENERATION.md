# Image Generation Engine Integration & Fallback Reference

This document provides a guide to the image generation architecture, selective fallback structure, and specifications for the Gemini Image API.

---

## 1. Specifications

### Supported Models
The engine dynamically selects one of the active Gemini image models based on system settings (`AI_MODEL` or the `image_model` config):
- `gemini-3.1-flash-image` (default)
- `gemini-2.5-flash-image`
- `gemini-3-pro-image`

### SDK Version
- **SDK:** `google-genai` Python library, version `2.15.0` (or above).
- **Core Call API:** `client.models.generate_content(...)` using the `IMAGE` modality.

---

## 2. Request Flow & Configuration

1. **Instantiation:** `GeminiImageProvider` resolves the credentials and target model dynamically from application configurations:
   ```python
   provider = GeminiImageProvider(model_name="gemini-3.1-flash-image")
   ```
2. **Execution:** It configures the modality payload:
   ```python
   from google.genai.types import GenerateContentConfig, Modality

   response = client.models.generate_content(
       model=self.model_name,
       contents=prompt,
       config=GenerateContentConfig(
           response_modalities=[Modality.IMAGE]
       )
   )
   ```

---

## 3. Response Parsing

The binary image data is extracted directly from the response part candidates:
```python
img_bytes = None
for part in response.candidates[0].content.parts:
    if part.inline_data:
        img_bytes = part.inline_data.data
        break
```
The raw `bytes` block is returned, validated by verifying it represents a playable and non-corrupted image container via Pillow (`PIL.Image.open().verify()`), and exported to disk as a PNG (e.g. `scene_001.png`).

---

## 4. Error Handling & Fallback Behavior

The image generator implements a **Selective Fallback** hierarchy to balance robust execution in production with clear tracebacks during development.

### Selective Fallback Execution
The engine handles expected API rate limits, network interruptions, or transient errors by falling back to high-quality local Pillow gradient cards:
- **Expected Exceptions caught:**
  - `google.genai.errors.APIError` (includes quota limits like `429 RESOURCE_EXHAUSTED`, bad requests, or unsupported models)
  - `httpx.HTTPError` (network/HTTP-level connectivity drops)
  - `ConnectionError`
  - `TimeoutError`
- **Fallback Action:** Logs a warning and generates a color card matching output size.

### Traceback Bubbling for Development
- **Unexpected Exceptions (e.g. `TypeError`, `AttributeError`, `ValueError`):**
  These exceptions bypass the fallback check entirely, logging the full traceback and raising to alert developers of logical/runtime defects during development.
