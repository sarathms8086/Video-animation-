from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from .pipeline_state import PipelineStage

class ExecutionContext(BaseModel):
    """Tracks running execution metadata, timestamps, and parameters of the pipeline stage run."""
    project_id: str = Field(default="", description="Target Project identifier.")
    provider: str = Field(default="", description="The AI provider utilized.")
    model: str = Field(default="", description="The AI model utilized.")
    started_at: datetime = Field(default_factory=datetime.utcnow, description="Stage starting timestamp.")
    finished_at: Optional[datetime] = Field(default=None, description="Stage finishing timestamp.")
    current_stage: PipelineStage = Field(default=PipelineStage.INITIALIZED, description="Current progress stage state.")
    execution_time: float = Field(default=0.0, description="Stage duration in seconds.")
    retry_count: int = Field(default=0, description="Count of attempts/retries.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata dictionary.")
