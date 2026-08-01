CHARACTER_PROMPT_TEMPLATE = """# Character Prompt Reference

This document serves as a consistent visual reference for all characters in the story.

{characters_content}
"""

CHARACTER_SECTION_TEMPLATE = """## Character: {name}
- **Role**: {role} ({importance})
- **Species**: {species}
- **Gender/Age**: {gender}, {age_group}
- **Appearance Details**:
  - Head/Face: {head_detail}
  - Eyes: {eyes_detail}
  - Body Build: {body_detail}
  - Skin/Fur/Hair: {fur_detail} ({fur_color})
  - Facial Features: {facial_features}
- **Clothing**: {clothing}
- **Accessories**: {accessories}
- **Color Palette**: {colors}
- **Typical Expressions**: {expressions}
- **Consistency Rules**: {consistency_rules}
- **Negative Rules**: {negative_rules}

---
"""

BACKGROUND_PROMPT_TEMPLATE = """# Reusable Environments & Backdrops Reference

This document serves as a consistent visual reference for all environment backdrops.

{backgrounds_content}
"""

BACKGROUND_SECTION_TEMPLATE = """## Environment backdrop: {name}
- **Visual Description**: {description}
- **Vegetation**: {vegetation}
- **Architecture/Structures**: {architecture}
- **Weather & Season**: {weather}, {season}
- **Recurring Objects**: {recurring_objects}
- **Lighting Setup**: {lighting}
- **Atmosphere & Mood**: {atmosphere}

---
"""

NARRATION_PROMPT_TEMPLATE = """# Voice & Narration Prompt

Voice instructions for Speech generation engines.

- **Tone**: {tone}
- **Emotion/Mood**: {emotion}
- **Pacing**: {pacing}
- **Target Audience / Age Group**: {target_age}
- **Language**: {language}
"""

THUMBNAIL_PROMPT_TEMPLATE = """# YouTube Video Thumbnail Prompt

Use this prompt to generate a highly clickable, bright, and emotional YouTube thumbnail.

- **Visual Subject**: {thumbnail_subject}
- **Characters**: {thumbnail_characters}
- **Setting/Background backdrop**: {thumbnail_setting}
- **Composition modifiers**: Eye-catching focal point, close-up/medium shot of main characters, optimized for mobile screens.
- **Style modifiers**: Bright colors, highly emotional facial expressions, Pixar-quality 3D animation style, cinematic lighting, soft focus background, highly detailed.
- **Negative Prompt**: Text, words, letters, signatures, watermark, logo, low quality, dark mood.
```
{image_prompt_str}
```
"""

SCENE_PROMPT_TEMPLATE = """# Scene {sequence_number:03d}: {title}

Use this prompt to generate the keyframe image for this scene.

## Midjourney / Image Generator Prompt
**Prompt**: {image_prompt}

- **Environment Setting**: {environment}
- **Involved Characters**: {characters_list}
- **Actions Description**: {action_description}
- **Lighting**: {lighting}
- **Mood**: {mood}
- **Camera Angle/Setup**: {camera_setup}
- **Rendering Style**: {rendering_style}
- **Negative Prompt**: {negative_prompt}
"""
