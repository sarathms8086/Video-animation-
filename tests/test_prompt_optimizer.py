import pytest
import json
from pathlib import Path
import sys

# Ensure project directories are in import path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
ai_dir = src_dir / "ai"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
if str(ai_dir) not in sys.path:
    sys.path.append(str(ai_dir))

from models import (
    ProductionPackage, Project, Story, Character, Appearance, StoryPlan, Scene,
    VisualBible, StyleGuide, EnvironmentVisual, CharacterVisual, NegativePromptRules,
    PromptFile, PromptType, PromptPackage, OptimizedPromptPackage, OptimizedPrompt, ImageSettings
)
from prompt_package.generator import PromptPackageGenerator
from prompt_optimizer.optimizer import PromptOptimizationEngine
from prompt_optimizer.validator import PromptOptimizerValidator, PromptOptimizerValidationError


@pytest.fixture
def mock_context_data():
    project = Project(id="test_optimizer_proj")
    
    # Story
    project.story = Story(
        title="Fluffy Tail",
        summary="A story about Pip the red squirrel.",
        setting="Sunny Pine Forest",
        tone="Inspirational",
        language="English",
        target_age="Kids"
    )
    
    # Characters
    app = Appearance(head="small rounded", texture="fluffy fur", fur_color="orange-red")
    char = Character(
        id="pip_char",
        name="Pip",
        role="Protagonist",
        importance="Main",
        species="Squirrel",
        appearance=app,
        clothing="blue vest",
        accessories=["small backpack"]
    )
    project.characters = [char]
    
    # StoryPlan
    project.story_plan = StoryPlan(
        title="Fluffy Tail Outline",
        estimated_scene_count=1,
        pacing="lively",
        target_audience="Kids"
    )
    
    # Scene
    s1 = Scene(
        id="s1",
        sequence_number=1,
        title="Pip climbs the tree",
        location="Sunny Pine Forest",
        narration="Pip climbed high up into the sunny pine forest canopy.",
        involved_characters=["Pip"],
        camera="wide angle shot"
    )
    project.scenes = [s1]
    
    # VisualBible
    vb_char = CharacterVisual(
        character_id="pip_char",
        canonical_description="A cute orange-red squirrel with fluffy tail and big eyes",
        clothing="blue vest",
        accessories=["small backpack"],
        style_notes="Make him express curiosity."
    )
    vb_env = EnvironmentVisual(
        id="e1",
        name="Sunny Pine Forest",
        description="A golden pine canopy under glowing sunlight.",
        vegetation="tall pine needles",
        lighting="golden hour backlighting"
    )
    project.visual_bible = VisualBible(
        characters=[vb_char],
        environments=[vb_env],
        style_guide=StyleGuide(rendering_style="Pixar 3D style illustration"),
        negative_rules=NegativePromptRules(global_negative="blurry, distorted face")
    )
    
    return ProductionPackage(project=project)


def test_optimization_engine_fallback_flow(mock_context_data, tmp_path):
    """Verifies that PromptOptimizationEngine enriches prompts using rule-based fallback and writes them to disk."""
    # 1. Generate base prompts
    base_generator = PromptPackageGenerator(output_dir=tmp_path)
    base_pkg = base_generator.generate(mock_context_data)
    
    # 2. Optimize (with no LLM engine injected to trigger fallback path)
    optimizer = PromptOptimizationEngine(ai_engine=None, output_dir=tmp_path)
    opt_pkg = optimizer.optimize(base_pkg, mock_context_data)
    
    # Assert counts: base has 5 files (character, background, narration, thumbnail, scene_001)
    assert len(opt_pkg.files) == 5
    assert len(opt_pkg.optimized_files) == 5
    
    # Assert filenames
    opt_filenames = {o.name for o in opt_pkg.optimized_files}
    expected_opt_filenames = {
        "character_optimized.md",
        "background_optimized.md",
        "narration_optimized.md",
        "thumbnail_optimized.md",
        "scene_001_optimized.md"
    }
    assert opt_filenames == expected_opt_filenames
    
    # Verify files written to disk
    for fn in expected_opt_filenames:
        written_file = tmp_path / fn
        assert written_file.exists()
        content = written_file.read_text(encoding="utf-8")
        assert content.strip()
        assert "TODO" not in content
        
        # Verify Visual Bible rendering style is referenced in scene & character optimized files
        if "scene" in fn or "character" in fn:
            assert "pixar" in content.lower() or "3d" in content.lower()

        # Verify character name is preserved
        if "scene" in fn:
            assert "Pip" in content

    # Verify negative_prompt.md exists
    neg_file = tmp_path / "negative_prompt.md"
    assert neg_file.exists()
    assert "blurry, distorted face" in neg_file.read_text()

    # Verify image_settings.json exists
    settings_file = tmp_path / "image_settings.json"
    assert settings_file.exists()
    with settings_file.open("r") as f:
        meta = json.load(f)
    assert meta["aspect_ratio"] == "16:9"
    assert meta["style"] == "Pixar 3D style illustration"


def test_validator_fails_if_character_lost(mock_context_data):
    """Verifies that validation fails if a character name present in the base prompt is missing in the optimized output."""
    validator = PromptOptimizerValidator()
    
    # Pip is in the base, but absent in the optimized content
    base_file = PromptFile(name="scene_001.md", prompt_type=PromptType.SCENE, content="Pip climbs the tree")
    opt_file = OptimizedPrompt(
        name="scene_001_optimized.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor illustration of squirrel climbing the tree. pixar 3d style",
        original_name="scene_001.md"
    )
    
    opt_package = OptimizedPromptPackage(
        files=[base_file],
        optimized_files=[opt_file],
        negative_prompt="blurry",
        image_settings=ImageSettings()
    )
    
    with pytest.raises(PromptOptimizerValidationError) as exc:
        validator.validate(opt_package, mock_context_data)
        
    assert "Character name 'Pip' was lost" in str(exc.value)


def test_validator_fails_if_style_lost(mock_context_data):
    """Verifies that validation fails if Visual Bible style directions are completely absent in optimized prompts."""
    validator = PromptOptimizerValidator()
    
    # Rendering style is "Pixar 3D style illustration" in mock_context_data. 
    # The optimized content has no "pixar", "3d", "style", or "illustration" keywords.
    base_file = PromptFile(name="scene_001.md", prompt_type=PromptType.SCENE, content="Pip climbs the tree")
    opt_file = OptimizedPrompt(
        name="scene_001_optimized.md",
        prompt_type=PromptType.SCENE,
        content="# Scene 001\n**Prompt**: watercolor sketch of Pip climbing the tree.",
        original_name="scene_001.md"
    )
    
    opt_package = OptimizedPromptPackage(
        files=[base_file],
        optimized_files=[opt_file],
        negative_prompt="blurry",
        image_settings=ImageSettings()
    )
    
    with pytest.raises(PromptOptimizerValidationError) as exc:
        validator.validate(opt_package, mock_context_data)
        
    assert "does not reference the Visual Bible rendering style" in str(exc.value)
