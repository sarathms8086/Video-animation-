# TASK-009 – Pipeline Orchestrator

## Objective

Implement the Pipeline Orchestrator.

The Pipeline Orchestrator is responsible for executing the complete production pipeline in the correct order.

Business logic remains inside individual modules.

The orchestrator coordinates execution, tracks progress, and manages failures.

---

# Goal

Create a reusable orchestration layer capable of running the entire project pipeline.

Input

Project

Output

Updated Project

---

# Architecture

PipelineOrchestrator

↓

PipelineStage

↓

Individual Modules

StoryAnalyzer

CharacterBibleGenerator

StoryPlanner

SceneGenerator

VisualContinuityEngine

Future

PromptGenerator

ImageGenerator

NarrationGenerator

VideoAssembler

---

# Folder Structure

Create

src/

    pipeline/

        __init__.py

        orchestrator.py

        stage.py

        pipeline_state.py

        events.py

        execution_context.py

---

# Pipeline Stages

Create an enum representing execution stages.

Suggested values

INITIALIZED

TRANSCRIPT_READY

STORY_ANALYZED

CHARACTERS_READY

STORY_PLANNED

SCENES_READY

VISUAL_BIBLE_READY

PROMPTS_READY

ASSETS_READY

VIDEO_READY

COMPLETED

FAILED

---

# Execution Context

Create a reusable ExecutionContext.

Suggested fields

project_id

provider

model

started_at

finished_at

current_stage

execution_time

retry_count

metadata

---

# Orchestrator Responsibilities

- Execute modules in order.
- Update Project state.
- Stop on unrecoverable failures.
- Emit pipeline events.
- Log execution times.
- Record stage transitions.
- Support dependency injection.
- Prepare for future resume capability.

---

# Events

Create lightweight event models.

Examples

PipelineStarted

StageStarted

StageCompleted

StageFailed

PipelineCompleted

---

# State Tracking

Expand the Project model with

pipeline_state

execution_history

last_completed_stage

---

# Error Handling

Handle

module failures

validation failures

AI failures

unexpected exceptions

The orchestrator must never swallow exceptions silently.

---

# Logging

Log

pipeline start

stage start

stage completion

execution duration

failure reason

---

# Tests

Create

tests/test_pipeline_orchestrator.py

Mock all pipeline modules.

Test

- successful execution
- stage failure
- execution order
- state transitions
- event generation

Never call real AI.

---

# Documentation

Create

docs/PIPELINE.md

Explain

overall workflow

execution lifecycle

future resumability

Update

README.md

ROADMAP.md

ARCHITECTURE.md

---

# Coding Standards

- Python 3.10+
- Type hints
- Docstrings
- Dependency Injection
- PEP8
- No provider-specific logic

---

# Acceptance Criteria

PipelineOrchestrator imports successfully.

Pipeline executes stages in the correct order.

Execution state updates correctly.

Events are generated.

Tests pass.

Project builds successfully.

Ready for TASK-010.
