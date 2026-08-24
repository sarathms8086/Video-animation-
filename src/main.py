import sys
import argparse
import logging
import time
import json
from pathlib import Path
from datetime import datetime

# Add src folder to path to allow correct absolute import routing
sys.path.append(str(Path(__file__).resolve().parent))

from config import CONFIG, ConfigurationError
from models import Project, Asset, Metadata
from ai_provider import get_provider
from ai import AIEngine
from story_analyzer import StoryAnalyzer
from character_extractor import CharacterBibleGenerator
from story_planner import StoryPlanner
from scene_generator import SceneGenerator
from visual_continuity import VisualContinuityEngine
from production import ProductionPackageBuilder
from downloader import YouTubeDownloader
from transcript_loader import TranscriptLoader
from ai.metrics import METRICS

from pipeline import PipelineOrchestrator, PipelineStarted
from pipeline.events import (
    StageStarted,
    StageCompleted,
    StageFailed,
    PipelineCompleted,
)

# Configure primary structured file logger
log_dir = Path(__file__).resolve().parent.parent / "logs"
log_dir.mkdir(exist_ok=True)
log_file = log_dir / "pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("main_pipeline")

def parse_args() -> argparse.Namespace:
    """Parses command line arguments."""
    parser = argparse.ArgumentParser(description="AI Children's Story Video Automation Platform Pipeline.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", type=str, help="YouTube video URL to download subtitles from.")
    group.add_argument("--transcript", type=str, help="Path to local subtitle SRT file or clean transcript text.")
    parser.add_argument("--output", type=str, default="output", help="Directory where pipeline output files are saved.")
    return parser.parse_args()

def main() -> None:
    """End-to-end integration entry point executing complete production pipeline stages."""
    args = parse_args()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("=" * 60)
    logger.info("Initializing Video Automation Platform E2E Integration Pipeline")
    logger.info("=" * 60)

    # Telemetry parameters
    warnings_list = []
    errors_list = []
    completed_stages = []
    failed_stages = []

    # Reset metrics collector for this pipeline run
    METRICS.reset()

    # Get provider settings
    provider_name = CONFIG.ai_engine.provider
    model_name = CONFIG.ai_engine.model
    logger.info(f"Loaded config. Provider: {provider_name}, Model: {model_name}")

    # Set up project model
    project_id = f"proj_{int(time.time())}"
    project = Project(id=project_id)
    project.assets = Asset()
    project.metadata = Metadata()

    start_time = time.time()
    raw_transcript_path = None

    # Handle execution modes
    try:
        if args.url:
            logger.info(f"Execution Mode 2: Downloading auto-subtitles for URL: {args.url}")
            downloader = YouTubeDownloader()
            subtitles_dir = Path(CONFIG.paths.subtitles_dir)
            raw_subtitle_file = downloader.download_subtitles(args.url, subtitles_dir)
            
            # Loader cleans the subtitles
            loader = TranscriptLoader(raw_subtitle_file)
            raw_text = loader.load()
            clean_text = loader.clean(raw_text)
            
            # Save clean transcript file
            transcripts_dir = Path(CONFIG.paths.transcripts_dir)
            clean_transcript_file = transcripts_dir / f"{raw_subtitle_file.stem}_clean.txt"
            loader.save(clean_text, clean_transcript_file)
            
            # Assign assets
            project.assets.transcript = clean_text
            project.source_url = args.url
            project.title = raw_subtitle_file.stem
            project.metadata.youtube_id = raw_subtitle_file.stem.split(".")[0]
            logger.info("Subtitles downloaded, cleaned, and assigned to project transcript asset.")

        elif args.transcript:
            transcript_path = Path(args.transcript)
            logger.info(f"Execution Mode 1: Loading transcript from file: {transcript_path}")
            if not transcript_path.exists():
                raise FileNotFoundError(f"Transcript path not found: {transcript_path}")

            # Check if input is a subtitle file
            if transcript_path.suffix in (".srt", ".vtt"):
                loader = TranscriptLoader(transcript_path)
                raw_text = loader.load()
                clean_text = loader.clean(raw_text)
                
                # Save clean transcript file
                clean_transcript_path = transcript_path.parent / f"{transcript_path.stem}_clean.txt"
                loader.save(clean_text, clean_transcript_path)
                project.assets.transcript = clean_text
            else:
                with transcript_path.open("r", encoding="utf-8") as f:
                    clean_text = f.read().strip()
                project.assets.transcript = clean_text

            project.title = transcript_path.stem
            logger.info("Local transcript loaded and assigned to project transcript asset.")

    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Failed to prepare project transcript: {e}")
        errors_list.append(str(e))
        report = {
            "execution_time": duration,
            "completed_stages": completed_stages,
            "failed_stages": ["TRANSCRIPT_PREPARATION"],
            "provider": provider_name,
            "model": model_name,
            "warnings": warnings_list,
            "errors": errors_list,
            "metrics": METRICS.get_report()
        }
        with (output_dir / "pipeline_report.json").open("w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        sys.exit(1)

    # Initialize AI Engine and individual modules
    try:
        original_model = CONFIG.ai_engine.model
        resolved_model = original_model
        reason = "Configuration-based direct selection."
        supported_methods = ["generateContent"]

        # Dynamic Gemini model discovery check
        if provider_name.lower() == "gemini":
            from providers.model_selector import GeminiModelSelector
            selector = GeminiModelSelector()
            try:
                resolved_model = selector.select_best_model(original_model)
                # Update config dynamically
                CONFIG.ai_engine.model = resolved_model
                model_name = resolved_model
                
                reason = selector.selection_reason
                supported_methods = selector.supported_methods
                
                # Check support
                if not selector.registry.is_supported(resolved_model):
                    available = selector.registry.list_models()
                    avail_str = "\n".join([f"  - {m}" for m in available])
                    raise ConfigurationError(
                        f"Configured model:\n{original_model}\n\n"
                        f"Available models:\n{avail_str}"
                    )
            except Exception as e:
                if isinstance(e, ConfigurationError):
                    raise e
                logger.warning(f"Could not check available models dynamically: {e}. Falling back to default settings.")
                resolved_model = original_model

        # Logging formatted output exactly as requested
        logger.info(f"Provider:\n{provider_name.capitalize()}\n")
        logger.info(f"Configured:\n{original_model}\n")
        logger.info(f"Resolved:\n{resolved_model}\n")
        logger.info(f"Reason for selection:\n{reason}\n")
        logger.info(f"Supported methods:\n{supported_methods}\n")

        ai_provider = get_provider(provider_name)
        ai_engine = AIEngine(ai_provider=ai_provider)

        story_analyzer = StoryAnalyzer(ai_provider=ai_provider)
        character_generator = CharacterBibleGenerator(ai_engine=ai_engine)
        story_planner = StoryPlanner(ai_engine=ai_engine)
        scene_generator = SceneGenerator(ai_engine=ai_engine)
        visual_continuity_engine = VisualContinuityEngine(ai_engine=ai_engine)
        package_builder = ProductionPackageBuilder()

        # Connect modules inside Orchestrator
        orchestrator = PipelineOrchestrator(
            story_analyzer=story_analyzer,
            character_generator=character_generator,
            story_planner=story_planner,
            scene_generator=scene_generator,
            visual_continuity_engine=visual_continuity_engine,
            package_builder=package_builder,
            ai_engine=ai_engine
        )

        # Wire event listener callback
        def event_listener(event):
            if isinstance(event, StageCompleted):
                completed_stages.append(event.stage.value)
            elif isinstance(event, StageFailed):
                failed_stages.append(event.stage.value)
                errors_list.append(f"Stage {event.stage.value} failed: {event.error_message}")

        orchestrator.register_listener(event_listener)

        logger.info("Starting pipeline stage orchestration...")
        production_package = orchestrator.run(project)
        duration = time.time() - start_time

        logger.info("Pipeline completed successfully! Writing output files...")

        # Write output/ project.json
        project_json_path = output_dir / "project.json"
        with project_json_path.open("w", encoding="utf-8") as f:
            f.write(project.model_dump_json(indent=2))

        # Write output/ production_package.json
        package_json_path = output_dir / "production_package.json"
        with package_json_path.open("w", encoding="utf-8") as f:
            f.write(production_package.model_dump_json(indent=2))

        # Generate Prompt Package (TASK-018)
        from prompt_package.generator import PromptPackageGenerator
        logger.info("Generating production Prompt Package...")
        prompt_generator = PromptPackageGenerator(output_dir=output_dir / "prompts")
        prompt_package = prompt_generator.generate(production_package)

        # Optimize Prompt Package (TASK-019)
        from prompt_optimizer.optimizer import PromptOptimizationEngine
        logger.info("Running Prompt Optimization Engine...")
        optimizer_engine = PromptOptimizationEngine(
            ai_engine=orchestrator.ai_engine,
            output_dir=output_dir / "prompts"
        )
        opt_package = optimizer_engine.optimize(prompt_package, production_package)

        # Stage event reporting for IMAGE_GENERATION stage
        from pipeline.pipeline_state import PipelineStage
        
        stage_enum = PipelineStage.IMAGE_GENERATION
        stage_start_time = time.time()
        logger.info(f"Starting stage: {stage_enum.value}")
        orchestrator._emit(StageStarted(project_id=project.id, stage=stage_enum))
        project.pipeline_state = stage_enum

        try:
            # Generate Scene Images (TASK-020/025)
            from image_generation.generator import ImageGenerationEngine
            logger.info("Running Image Generation Engine (TASK-025)...")
            image_engine = ImageGenerationEngine(
                output_dir=output_dir / "05_images"
            )
            image_package = image_engine.generate(opt_package, production_package)

            # Update project assets with generated image paths
            image_paths = [img.file_path for img in image_package.images]
            if not project.assets:
                project.assets = Asset()
            project.assets.images = image_paths

            stage_execution_time = time.time() - stage_start_time
            logger.info(f"Completed stage: {stage_enum.value} in {stage_execution_time:.2f}s")
            
            project.pipeline_state = stage_enum
            project.last_completed_stage = stage_enum
            completed_stages.append(stage_enum.value)
            
            orchestrator._emit(StageCompleted(project_id=project.id, stage=stage_enum, execution_time=stage_execution_time))

        except Exception as e:
            logger.error(f"Stage {stage_enum.value} failed: {e}")
            orchestrator._emit(StageFailed(project_id=project.id, stage=stage_enum, error_message=str(e)))
            project.pipeline_state = PipelineStage.FAILED
            failed_stages.append(stage_enum.value)
            raise e

        # Stage event reporting for NARRATION / ASSETS_READY stage
        stage_enum = PipelineStage.ASSETS_READY
        stage_start_time = time.time()
        logger.info(f"Starting stage: {stage_enum.value} (Narration Generation)")
        orchestrator._emit(StageStarted(project_id=project.id, stage=stage_enum))

        try:
            from narration.generator import NarrationGenerationEngine
            logger.info("Running Narration Generation Engine (TASK-022)...")
            narration_engine = NarrationGenerationEngine(
                output_dir=output_dir / "07_audio"
            )
            audio_package = narration_engine.generate(opt_package, production_package)

            audio_paths = [a.file_path for a in audio_package.audio_assets]
            project.assets.audio = audio_paths

            stage_execution_time = time.time() - stage_start_time
            logger.info(f"Completed stage: {stage_enum.value} in {stage_execution_time:.2f}s")
            project.last_completed_stage = stage_enum
            completed_stages.append(stage_enum.value)
            orchestrator._emit(StageCompleted(project_id=project.id, stage=stage_enum, execution_time=stage_execution_time))

        except Exception as e:
            logger.error(f"Stage {stage_enum.value} (Narration) failed: {e}")
            orchestrator._emit(StageFailed(project_id=project.id, stage=stage_enum, error_message=str(e)))
            project.pipeline_state = PipelineStage.FAILED
            failed_stages.append(stage_enum.value)
            raise e

        # Stage event reporting for VIDEO_READY stage (Video Synthesis, Assembly, and Final Movie)
        stage_enum = PipelineStage.VIDEO_READY
        stage_start_time = time.time()
        logger.info(f"Starting stage: {stage_enum.value} (Video Generation & Assembly)")
        orchestrator._emit(StageStarted(project_id=project.id, stage=stage_enum))

        try:
            # 1. Video Generation Engine
            from video_generation.generator import VideoGenerationEngine
            logger.info("Running Video Generation Engine (TASK-021)...")
            video_engine = VideoGenerationEngine(
                output_dir=output_dir / "06_videos",
                images_dir=output_dir / "05_images"
            )
            video_package = video_engine.generate(opt_package)
            video_paths = [v.file_path for v in video_package.videos]
            project.assets.videos = video_paths

            # 2. Scene Assembly Engine (Sync Video & Audio per scene)
            from scene_assembly.assembler import SceneAssemblyEngine
            logger.info("Running Scene Assembly Engine (TASK-023)...")
            assembly_engine = SceneAssemblyEngine(
                output_dir=output_dir / "08_scenes",
                videos_dir=output_dir / "06_videos",
                audio_dir=output_dir / "07_audio",
                images_dir=output_dir / "05_images"
            )
            scene_package = assembly_engine.generate(opt_package)

            # 3. Final Movie Builder (Concat all scenes into final movie)
            from movie_builder.builder import MovieBuilder
            logger.info("Running Final Movie Builder (TASK-04)...")
            movie_builder = MovieBuilder(
                output_dir=output_dir / "09_final",
                scenes_dir=output_dir / "08_scenes"
            )
            movie_package = movie_builder.build(production_package)
            if hasattr(project, "output") and project.output:
                project.output.final_video = str(movie_package.movie.file_path)

            stage_execution_time = time.time() - stage_start_time
            logger.info(f"Completed stage: {stage_enum.value} in {stage_execution_time:.2f}s")
            project.last_completed_stage = stage_enum
            completed_stages.append(stage_enum.value)
            orchestrator._emit(StageCompleted(project_id=project.id, stage=stage_enum, execution_time=stage_execution_time))

        except Exception as e:
            logger.error(f"Stage {stage_enum.value} (Video/Movie) failed: {e}")
            orchestrator._emit(StageFailed(project_id=project.id, stage=stage_enum, error_message=str(e)))
            project.pipeline_state = PipelineStage.FAILED
            failed_stages.append(stage_enum.value)
            raise e

        # Calculate final execution duration
        duration = time.time() - start_time
        
        # Write output/ project.json (with updated asset paths)
        project_json_path = output_dir / "project.json"
        with project_json_path.open("w", encoding="utf-8") as f:
            f.write(project.model_dump_json(indent=2))

        # Write output/ production_package.json (with updated assets)
        production_package.project = project
        package_json_path = output_dir / "production_package.json"
        with package_json_path.open("w", encoding="utf-8") as f:
            f.write(production_package.model_dump_json(indent=2))

        # Emit Pipeline Completed
        orchestrator._emit(PipelineCompleted(project_id=project.id, execution_time=duration))

        # Write output/ pipeline_report.json
        report_json_path = output_dir / "pipeline_report.json"
        report = {
            "execution_time": duration,
            "completed_stages": completed_stages,
            "failed_stages": failed_stages,
            "provider": provider_name,
            "model": model_name,
            "warnings": warnings_list,
            "errors": errors_list,
            "metrics": METRICS.get_report()
        }
        with report_json_path.open("w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        logger.info(f"All files and media assets saved successfully to output directory: {output_dir}")
        logger.info("=" * 60)

    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Pipeline orchestration run failed: {e}")
        errors_list.append(str(e))
        
        # Save failure report
        report = {
            "execution_time": duration,
            "completed_stages": completed_stages,
            "failed_stages": failed_stages or ["ORCHESTRATION_FAILURE"],
            "provider": provider_name,
            "model": model_name,
            "warnings": warnings_list,
            "errors": errors_list,
            "metrics": METRICS.get_report()
        }
        with (output_dir / "pipeline_report.json").open("w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        sys.exit(1)

if __name__ == "__main__":
    main()
