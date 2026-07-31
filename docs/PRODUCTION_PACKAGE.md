# Production Package Generator

This document details the architecture, component structure, validation gates, and downstream interfaces of the Production Package Generator located under `src/production/`.

---

## 1. Core Purpose

The **Production Package Generator** consolidates all structured project outputs (Story, Characters, StoryPlan, Scenes, VisualBible) into a single immutable `ProductionPackage` object.

By acting as a static snapshot checkpoint, it separates the text analysis pipeline from the resource-intensive media asset generation steps (image synthesis, narration voicing, video assembly).

---

## 2. Component Structures

The `ProductionPackage` aggregates the following configuration models:
* **`ProductionMetadata`**: Tracks Project ID, Title, and package Schema version.
* **`RenderSettings`**: Output dimensions, aspect ratio constraints (e.g. 16:9, 4:3), and animation frame rates (fps).
* **`AssetRequirements`**: Chronological counts of asset requirements (image count, narration audio count, video clip count).
* **`GenerationSettings`**: Selects target image and voice synthesizer providers.
* **`ExportSettings`**: Defines final video formats (e.g. MP4) and subtitle flags.
* **`QualityTargets`**: Controls bitrates and compression.

---

## 3. Validation Gates

To ensure pipeline integrity, the `ProductionPackageBuilder` enforces validation checks prior to compilation, throwing descriptive `ProductionPackageError` exceptions if any dependencies are missing:

* **Story Check**: Verifies that `project.story` has been mapped.
* **Characters Check**: Verifies that a character bible has been generated.
* **Story Plan Check**: Verifies that `project.story_plan` has been populated.
* **Scenes Check**: Verifies that scenes timeline array is non-empty.
* **Visual Bible Check**: Verifies that style guides and rules are present.
