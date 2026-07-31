# Character Bible Generator

This document details the purpose, pipeline workflow, and data structure constraints of the Character Bible Generator module located at `src/character_extractor.py`.

---

## 1. Core Purpose

The **Character Bible** acts as the single source of truth for character descriptors across the entire application. It produces consistent, reusable, and scene-independent physical/appearance definitions for every character in the story.

To prevent visual inconsistencies during rendering, subsequent pipeline modules (Scene Generator, Prompt Generator, Image Synthesizer) **must** query characters from `Project.characters` rather than parsing character descriptions dynamically.

---

## 2. Character Generation Workflow

The `CharacterBibleGenerator` class maps parameters under the following execution flow:

```
    [Project.story] + [Transcript]
                  │
                  ▼
         ┌─────────────────┐
         │  Prompt Loader  │  <-- Loads 'character_extraction/v1.md'
         └─────────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │ Prompt Renderer │  <-- Injects story details and transcript text
         └─────────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │    AI Engine    │  <-- Executes completion request via AIEngine
         └─────────────────┘
                  │
                  ▼ [Raw JSON Text]
         ┌─────────────────┐
         │    Validator    │  <-- Validates mappings to CharacterList model
         └─────────────────┘
                  │
                  ▼
        [Project.characters]   <-- Updates root Project registry master list
```

---

## 3. Integration Guidelines

Future visual generation steps query characters directly using their unique identifiers (`Character.id`) or names. 

Example consumption pattern:
```python
# Querying a character's visual description
character_map = {c.name: c for c in project.characters}

for scene in project.scenes:
    for char_name in scene.characters:
        character_profile = character_map.get(char_name)
        if character_profile:
            visual_palette = character_profile.appearance.fur_color
            clothing = character_profile.clothing
            # Integrate details into scene visual prompts...
```
