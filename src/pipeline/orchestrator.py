import logging
import time
from datetime import datetime
from typing import List, Callable, Optional, Any

import sys
from pathlib import Path

# Ensure src dir is in the import path
project_root = Path(__file__).resolve().parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from models import Project, ProductionPackage
from .pipeline_state import PipelineStage
from .execution_context import ExecutionContext
from .events import (
    PipelineEvent,
    PipelineStarted,
    StageStarted,
    StageCompleted,
    StageFailed,
    PipelineCompleted
)

logger = logging.getLogger(__name__)

class PipelineOrchestrator:
    """Orchestrates execution of automation stages in order, reporting status and transitions."""

    def __init__(self,
                 story_analyzer: Any,
                 character_generator: Any,
                 story_planner: Any,
                 scene_generator: Any,
                 visual_continuity_engine: Any,
                 package_builder: Any,
                 ai_engine: Optional[Any] = None):
        """Initializes the PipelineOrchestrator with injected module dependencies.

        Args:
            story_analyzer: StoryAnalyzer module instance.
            character_generator: CharacterBibleGenerator module instance.
            story_planner: StoryPlanner module instance.
            scene_generator: SceneGenerator module instance.
            visual_continuity_engine: VisualContinuityEngine module instance.
            package_builder: ProductionPackageBuilder module instance.
            ai_engine: Optional AIEngine instance for downstream engines.
        """
        self.story_analyzer = story_analyzer
        self.character_generator = character_generator
        self.story_planner = story_planner
        self.scene_generator = scene_generator
        self.visual_continuity_engine = visual_continuity_engine
        self.package_builder = package_builder
        self._ai_engine = ai_engine
        self.listeners: List[Callable[[PipelineEvent], None]] = []

    @property
    def ai_engine(self) -> Any:
        if self._ai_engine is not None:
            return self._ai_engine
        # Fallback to subcomponents
        for comp in [self.character_generator, self.story_planner, self.scene_generator, self.visual_continuity_engine]:
            if hasattr(comp, "ai_engine") and comp.ai_engine:
                return comp.ai_engine
        # Try wrapping story_analyzer.ai_provider if available
        if hasattr(self.story_analyzer, "ai_provider") and self.story_analyzer.ai_provider:
            from ai import AIEngine
            return AIEngine(ai_provider=self.story_analyzer.ai_provider)
        return None

    @ai_engine.setter
    def ai_engine(self, val: Any) -> None:
        self._ai_engine = val

    def register_listener(self, listener: Callable[[PipelineEvent], None]) -> None:
        """Registers a callback listener for pipeline event telemetry.

        Args:
            listener: A callable that accepts a PipelineEvent.
        """
        self.listeners.append(listener)

    def _emit(self, event: PipelineEvent) -> None:
        """Broadcasts telemetry events to all registered listeners.

        Args:
            event: Event object to emit.
        """
        for listener in self.listeners:
            try:
                listener(event)
            except Exception as e:
                logger.error(f"Failed to execute event listener: {e}")

    def run(self, project: Project) -> ProductionPackage:
        """Executes the pipeline stages in chronological order, generating a ProductionPackage.

        Args:
            project: Root Project tracking workspace automation.

        Returns:
            ProductionPackage: The completed production package.

        Raises:
            Exception: If any pipeline stage execution fails.
        """
        pipeline_start_time = time.time()
        logger.info(f"Pipeline started for Project ID: {project.id}")
        self._emit(PipelineStarted(project_id=project.id))

        transcript_text = ""
        if project.assets and project.assets.transcript:
            transcript_text = project.assets.transcript
        else:
            logger.warning("Project transcript asset is missing or empty.")

        # Define stages list in chronological order matching life-cycles
        stages_to_run = [
            (PipelineStage.STORY_ANALYZED, lambda p: setattr(p, "story", self.story_analyzer.analyze(transcript_text))),
            (PipelineStage.CHARACTERS_READY, lambda p: self.character_generator.generate(p, transcript_text)),
            (PipelineStage.STORY_PLANNED, lambda p: self.story_planner.plan(p, transcript_text)),
            (PipelineStage.SCENES_READY, lambda p: self.scene_generator.generate(p)),
            (PipelineStage.VISUAL_BIBLE_READY, lambda p: self.visual_continuity_engine.generate_bible(p))
        ]

        # Resumability check: Determine from which stage index we resume
        start_index = 0
        if project.last_completed_stage:
            for idx, (stage_enum, _) in enumerate(stages_to_run):
                if stage_enum == project.last_completed_stage:
                    start_index = idx + 1
                    logger.info(f"Resuming pipeline from stage index: {start_index} ({stage_enum})")
                    break

        for idx in range(start_index, len(stages_to_run)):
            stage_enum, stage_callable = stages_to_run[idx]
            
            # Map running component details for telemetry log
            if stage_enum == PipelineStage.STORY_ANALYZED:
                comp = self.story_analyzer
            elif stage_enum == PipelineStage.CHARACTERS_READY:
                comp = self.character_generator
            elif stage_enum == PipelineStage.STORY_PLANNED:
                comp = self.story_planner
            elif stage_enum == PipelineStage.SCENES_READY:
                comp = self.scene_generator
            else:
                comp = self.visual_continuity_engine

            provider = "unknown"
            model = "unknown"
            if hasattr(comp, "ai_engine") and comp.ai_engine:
                if hasattr(comp.ai_engine, "ai_provider") and comp.ai_engine.ai_provider:
                    provider = comp.ai_engine.ai_provider.__class__.__name__
                    model = getattr(comp.ai_engine.ai_provider, "model", "unknown")
            elif hasattr(comp, "ai_provider") and comp.ai_provider:
                provider = comp.ai_provider.__class__.__name__
                model = getattr(comp.provider, "model", "unknown") if hasattr(comp, "provider") else "unknown"

            stage_start_time = time.time()
            logger.info(f"Starting stage: {stage_enum.value}")
            self._emit(StageStarted(project_id=project.id, stage=stage_enum))
            project.pipeline_state = stage_enum

            try:
                stage_callable(project)
                
                stage_execution_time = time.time() - stage_start_time
                logger.info(f"Completed stage: {stage_enum.value} in {stage_execution_time:.2f}s")

                # Track ExecutionContext run parameters
                ctx = ExecutionContext(
                    project_id=project.id,
                    provider=provider,
                    model=model,
                    started_at=datetime.utcfromtimestamp(stage_start_time),
                    finished_at=datetime.utcnow(),
                    current_stage=stage_enum,
                    execution_time=stage_execution_time
                )
                project.execution_history.append(ctx)
                project.last_completed_stage = stage_enum
                self._emit(StageCompleted(project_id=project.id, stage=stage_enum, execution_time=stage_execution_time))

            except Exception as e:
                logger.error(f"Stage failed: {stage_enum.value}. Error: {e}")
                project.pipeline_state = PipelineStage.FAILED.value
                self._emit(StageFailed(project_id=project.id, stage=stage_enum, error_message=str(e)))
                # The orchestrator must never swallow exceptions silently.
                raise

        # Generate the final canonical production package
        try:
            logger.info("Generating production package...")
            pkg = self.package_builder.build(project)
        except Exception as e:
            logger.error(f"Production Package generation failed. Error: {e}")
            project.pipeline_state = PipelineStage.FAILED.value
            self._emit(StageFailed(project_id=project.id, stage=PipelineStage.COMPLETED, error_message=str(e)))
            raise

        total_time = time.time() - pipeline_start_time
        logger.info(f"Pipeline completed successfully in {total_time:.2f}s")
        project.pipeline_state = PipelineStage.COMPLETED.value
        self._emit(PipelineCompleted(project_id=project.id, total_execution_time=total_time))
        
        return pkg
