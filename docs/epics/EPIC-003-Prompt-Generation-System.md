# EPIC-003 – Prompt Generation System

## Vision

Transform structured story data into production-ready prompts for image, video, narration, and animation generation.

The Prompt Generation System consumes a validated ProductionPackage.

It does not understand transcripts.

It does not perform story analysis.

It only transforms structured production data into optimized prompts.

---

# Inputs

ProductionPackage

Contains

- Story
- Characters
- StoryPlan
- Scenes
- VisualBible
- ProductionSettings

---

# Outputs

PromptPackage

Containing

- Character prompts
- Scene prompts
- Background prompts
- Prop prompts
- Animation prompts
- Narration prompts
- Thumbnail prompts
- Cover image prompts
- Music prompts
- Metadata prompts

---

# Prompt Types

## Character Prompt

Canonical reusable prompt.

Never scene-specific.

---

## Scene Prompt

One prompt per scene.

Contains

- location
- characters
- actions
- lighting
- camera
- mood
- continuity

---

## Environment Prompt

Reusable.

Forest

Village

House

River

School

etc.

---

## Prop Prompt

Reusable assets.

Magic seed

Basket

Tree

Book

Lantern

etc.

---

## Animation Prompt

High-level animation instructions.

Camera movement

Character movement

Timing

Transitions

---

## Narration Prompt

Voice instructions.

Tone

Emotion

Pacing

Language

Pronunciation

---

## Thumbnail Prompt

YouTube thumbnail.

Click-worthy.

Consistent with story.

---

# Prompt Quality Rules

Every prompt must:

- be deterministic
- reference canonical character descriptions
- reference canonical environments
- avoid conflicting attributes
- avoid duplicated descriptions

---

# Versioning

Store prompts as

prompts/

    image/

        v1.md

    scene/

        v1.md

    narration/

        v1.md

    thumbnail/

        v1.md

---

# Validation

PromptPackage must be validated.

---

# Acceptance Criteria

PromptPackage successfully generated.

All prompts reference the Visual Bible.

No duplicated descriptions.

Ready for image generation.
