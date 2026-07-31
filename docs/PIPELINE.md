# Pipeline Orchestration Layer

This document details the architecture, stages, execution lifecycle, error handling, and resumability mechanics of the Pipeline Orchestrator located under `src/pipeline/`.

---

## 1. Overall Workflow & Stage Lifecycle

The `PipelineOrchestrator` coordinates the step-by-step sequential conversion of script parameters into validated production assets. Stage transitions are defined below:

```
    [INITIALIZED] ──► [STORY_ANALYZED] ──► [CHARACTERS_READY]
                                                  │
                                                  ▼
    [VISUAL_BIBLE_READY] ◄── [SCENES_READY] ◄── [STORY_PLANNED]
             │
             ▼
        [COMPLETED]
```

### Stage Mappings & Dependencies
1. **`STORY_ANALYZED`**: Calls `StoryAnalyzer.analyze` using clean transcripts. Updates `Project.story`.
2. **`CHARACTERS_READY`**: Calls `CharacterBibleGenerator.generate` compiling physical traits. Updates `Project.characters`.
3. **`STORY_PLANNED`**: Calls `StoryPlanner.plan` establishing pacing. Updates `Project.story_plan`.
4. **`SCENES_READY`**: Calls `SceneGenerator.generate` compiling narration/dialog blocks. Updates `Project.scenes`.
5. **`VISUAL_BIBLE_READY`**: Calls `VisualContinuityEngine.generate_bible` finalizing style details. Updates `Project.visual_bible`.

---

## 2. Resumability Mechanics

To prevent duplicate LLM calls on failed pipeline executions, the orchestrator checks `Project.last_completed_stage`. 

If set, it skips previously finished stages, starting execution from the subsequent stage:
```python
# Resumability check inside orchestrator.run()
start_index = 0
if project.last_completed_stage:
    for idx, (stage_enum, _) in enumerate(stages_to_run):
        if stage_enum == project.last_completed_stage:
            start_index = idx + 1
            break
```

---

## 3. Telemetry & Telemetry Events

The orchestrator registers listeners and emits lightweight event objects representing execution lifecycle:
* **`PipelineStarted`**: Triggered when the orchestrator starts execution.
* **`StageStarted`**: Triggered when an individual stage begins.
* **`StageCompleted`**: Triggered upon successful completion of a stage, logging duration.
* **`StageFailed`**: Triggered if a stage raises an exception, containing error details.
* **`PipelineCompleted`**: Triggered when all scheduled stages finish.
