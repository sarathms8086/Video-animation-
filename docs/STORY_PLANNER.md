# Story Planning Engine

This document details the purpose, workflow, and integration mapping of the Story Planning Engine located at `src/story_planner.py`.

---

## 1. Core Purpose & Role in Pipeline

The **Story Planner** converts raw stories, transcripts, and Character Bible entries into a structured production outline (StoryPlan) before full scene generation happens.

Its primary role is structural validation and pacing management:
* Grouping the narrative logically.
* Defining transition pacing styles (e.g. gentle vs. fast-paced).
* Generating scene-level outlines (actions summary, involved characters list, durations) rather than full visuals.

---

## 2. Planning Strategy Rules

To guarantee clean, production-ready plans, the `StoryPlanner` enforces several rules:
* **Story Integrity**: Preserves the original plot points without inventing new segments.
* **Balanced Pacing**: Guarantees durations match target age group capabilities.
* **Master Characters Registry**: Queries and maps characters using names verified in `Project.characters` to ensure consistency.

---

## 3. Relationship with Scene Generator

The output model `Project.story_plan` maps directly as input to the downstream **Scene Generator**:

```
        ┌──────────────────┐
        │   StoryPlanner   │
        └──────────────────┘
                 │
                 ▼ [StoryPlan Model]
        ┌──────────────────┐
        │  SceneGenerator  │  <-- Expands outlines into granular visual cues
        └──────────────────┘
```

The downstream scene generator reads the outlines list, expanding each item into full cinematically detailed prompts, camera angles, lighting details, and sound effects.
