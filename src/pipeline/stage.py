import abc
import sys
from pathlib import Path

# Add src folder to import path
project_root = Path(__file__).resolve().parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from models import Project
from .pipeline_state import PipelineStage

class PipelineStageRunner(abc.ABC):
    """Abstract base runner representing a stage execution block within the pipeline."""

    @property
    @abc.abstractmethod
    def stage_name(self) -> PipelineStage:
        """Returns the enum stage type of this runner."""
        pass

    @abc.abstractmethod
    def execute(self, project: Project) -> None:
        """Executes stage logic modifying the project context state.

        Args:
            project: Root Project context to update.
        """
        pass
