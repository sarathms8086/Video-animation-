# Visual Continuity Engine

This document details the purpose, workflow, and structure specifications of the Visual Continuity Engine located at `src/visual_continuity.py`.

---

## 1. Core Purpose

The **Visual Continuity Engine** generates a structured `VisualBible` representing the single source of truth for styles, characters, environments, recurring props, and lighting profiles.

By setting explicit visual profiles statically, it eliminates style drifts and descriptions shifting during downstream image asset synthesis:
* Downstream prompt generators query `Project.visual_bible` rather than dynamically crafting styles.
* It maps reusable assets, negative prompting rules, and aspect ratios globally.

---

## 2. Generating the Visual Bible

The engine is executed using parameters compiled from characters, story metrics, and chronological scenes:

```
    [Characters List] + [Story Metadata] + [Scenes Sequence]
                              │
                              ▼
                   ┌──────────────────────┐
                   │VisualContinuityEngine│
                   └──────────────────────┘
                              │
                              ▼ [VisualBible Model]
                   ┌──────────────────────┐
                   │      Validator       │
                   └──────────────────────┘
                              │
                              ▼
                     [Project.visual_bible]
```

---

## 3. Downstream Integrations

The downstream **Prompt Generator** combines the scene outlines with the corresponding visual profiles defined in the bible:

```
    [Scene Outline] + [VisualBible Profiles]
                            │
                            ▼
                   ┌─────────────────┐
                   │ PromptGenerator │
                   └─────────────────┘
                            │
                            ▼
             [Descriptive Midjourney Prompt]
```
For example, if a scene includes `involved_characters: ["Pip"]` in the location `Oak Woods`, the prompt generator fetches `VisualBible.characters["Pip"]` and `VisualBible.environments["Oak Woods"]` to format a detailed, consistent image creation query.
