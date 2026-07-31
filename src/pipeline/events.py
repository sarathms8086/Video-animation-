from datetime import datetime
from pydantic import BaseModel, Field
from .pipeline_state import PipelineStage

class PipelineEvent(BaseModel):
    """Base structural class representing pipeline telemetry event logs."""
    project_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class PipelineStarted(PipelineEvent):
    """Fired when the root pipeline begins orchestration execution."""
    pass

class StageStarted(PipelineEvent):
    """Fired when an isolated stage runner starts its execution."""
    stage: PipelineStage

class StageCompleted(PipelineEvent):
    """Fired when a stage completes successfully."""
    stage: PipelineStage
    execution_time: float

class StageFailed(PipelineEvent):
    """Fired when a stage execution fails due to exceptions."""
    stage: PipelineStage
    error_message: str

class PipelineCompleted(PipelineEvent):
    """Fired when all pipeline stages complete successfully."""
    total_execution_time: float
