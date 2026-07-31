import logging
import time
from datetime import datetime
from models import (
    Project,
    ProductionPackage,
    ProductionMetadata,
    RenderSettings,
    AssetRequirements,
    GenerationSettings,
    ExportSettings,
    QualityTargets
)

logger = logging.getLogger(__name__)

class ProductionPackageError(Exception):
    """Exception raised when ProductionPackageBuilder validation fails."""
    pass

class ProductionPackageBuilder:
    """Consolidates and validates structured project context into a canonical ProductionPackage."""

    def build(self, project: Project) -> ProductionPackage:
        """Aggregates Project data and creates a validated ProductionPackage.

        Args:
            project: Fully populated Project context.

        Returns:
            ProductionPackage: The immutable production-ready package.

        Raises:
            ProductionPackageError: If validation fails due to missing modules or empty lists.
        """
        start_time = time.time()
        logger.info(f"Starting Production Package build for Project ID: {project.id}")

        # Check story
        if not project.story:
            logger.error("Build failed: Project story metadata is missing.")
            raise ProductionPackageError("Project must contain a validated Story profile.")

        # Check characters
        if not project.characters:
            logger.error("Build failed: Project characters bible is empty or missing.")
            raise ProductionPackageError("Project must contain a character bible (non-empty characters list).")

        # Check story plan
        if not project.story_plan:
            logger.error("Build failed: Project story plan outline is missing.")
            raise ProductionPackageError("Project must contain a validated StoryPlan storyboard.")

        # Check scenes
        if not project.scenes:
            logger.error("Build failed: Project scenes list is empty or missing.")
            raise ProductionPackageError("Project must contain a non-empty list of timeline Scenes.")

        # Check visual bible
        if not project.visual_bible:
            logger.error("Build failed: Project visual bible guidelines are missing.")
            raise ProductionPackageError("Project must contain a validated VisualBible style guide.")

        # Aggregate settings
        metadata = ProductionMetadata(
            project_id=project.id,
            title=project.story.title or project.title or "Untitled Story",
            version="1.0.0"
        )

        # Pull default parameters dynamically from visual bible guides if present
        vb = project.visual_bible
        aspect_ratio = "16:9"
        if vb.style_guide and vb.style_guide.aspect_ratio:
            aspect_ratio = vb.style_guide.aspect_ratio

        fps = 24
        if vb.animation and vb.animation.frame_rate:
            try:
                # E.g. "24fps" -> 24
                fps_str = vb.animation.frame_rate.replace("fps", "").strip()
                fps = int(fps_str)
            except ValueError:
                pass

        render_settings = RenderSettings(
            aspect_ratio=aspect_ratio,
            resolution="1920x1080",
            fps=fps
        )

        scenes_count = len(project.scenes)
        asset_requirements = AssetRequirements(
            image_count=scenes_count,
            narration_count=scenes_count,
            video_count=scenes_count
        )

        generation_settings = GenerationSettings()
        export_settings = ExportSettings()
        quality_targets = QualityTargets()

        pkg = ProductionPackage(
            project=project,
            metadata=metadata,
            render_settings=render_settings,
            asset_requirements=asset_requirements,
            generation_settings=generation_settings,
            export_settings=export_settings,
            quality_targets=quality_targets,
            created_at=datetime.utcnow(),
            version="1.0.0"
        )

        build_duration = time.time() - start_time
        logger.info(
            f"Successfully built Production Package for project: {project.id}. "
            f"Scenes: {scenes_count}, Duration: {build_duration:.4f}s"
        )
        return pkg
