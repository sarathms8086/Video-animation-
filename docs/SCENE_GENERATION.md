# Scene Generation Engine

This document details the purpose, workflow, and integration mapping of the Scene Generation Engine located at `src/scene_generator.py`.

---

## 1. Core Purpose & Workflow

The **Scene Generation Engine** translates a production storyboard `StoryPlan` into a sequenced list of verified `Scene` objects.

```
    [Project.story_plan] + [Project.characters]
                        │
                        ▼
               ┌──────────────────┐
               │  SceneGenerator  │
               └──────────────────┘
                        │
                        ▼ [SceneList Model]
               ┌──────────────────┐
               │    Validator     │  <-- Validates mappings to SceneList
               └──────────────────┘
                        │
                        ▼
                [Project.scenes]
```

It expands high-level outlines into complete descriptions containing:
* Narrator narration blocks.
* Detailed location settings (time of day, environment details).
* Character actions and dialogue lines.
* Camera movements and lighting suggestions.

---

## 2. Pipeline Relationships

```
┌──────────────────┐
│   StoryPlanner   │
└──────────────────┘
         │
         ▼ [StoryPlan outlines]
┌──────────────────┐
│  SceneGenerator  │
└──────────────────┘
         │
         ▼ [List[Scene]]
┌──────────────────┐
│ PromptGenerator  │  <-- Converts scene metrics into rich Midjourney prompts
└──────────────────┘
```

### Relationship with Story Planner
The Story Planner creates high-level production outlines (goals, scene count, pacing). The `SceneGenerator` consumes this outline and details it without changing the plot points.

### Relationship with Prompt Generator
The `SceneGenerator` creates implementation-neutral scene descriptions. The downstream `PromptGenerator` consumes these scenes, maps the involved characters to the Character Bible visual profiles, and compiles rich descriptive text strings for image generators (like Midjourney).
