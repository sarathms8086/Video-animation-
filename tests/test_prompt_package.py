import pytest
import shutil
from pathlib import Path
import sys

# Ensure src/ and src/ai/ are in the import path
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
    PromptFile, PromptType, PromptPackage
)
from prompt_package.generator import PromptPackageGenerator
from prompt_package.validator import PromptPackageValidator, PromptPackageValidationError


@pytest.fixture
def mock_production_package():
    # Construct a valid Project
    project = Project(id="test_prompt_pkg_proj")
    
    # Story
    project.story = Story(
        title="Brave Pip",
        summary="Pip the squirrel faces his fears.",
        setting="Forest",
        tone="Cheerful",
        language="English",
        target_age="3-5"
    )
    
    # Characters
    app = Appearance(head="small", texture="fluffy", fur_color="brown")
    char = Character(
        id="c1",
        name="Pip",
        role="Protagonist",
        importance="Main",
        species="Squirrel",
        appearance=app,
        clothing="red hoodie",
        accessories=["acorn bucket"]
    )
    project.characters = [char]
    
    # StoryPlan
    project.story_plan = StoryPlan(
        title="Brave Pip Outline",
        estimated_scene_count=2,
        pacing="lively",
        target_audience="3-5"
    )
    
    # Scenes
    s1 = Scene(
        id="s1",
        sequence_number=1,
        title="Pip enters the woods",
        location="Woods",
        narration="Once upon a time, Pip walked into the deep woods.",
        involved_characters=["Pip"],
        camera="medium shot"
    )
    s2 = Scene(
        id="s2",
        sequence_number=2,
        title="Pip meets an owl",
        location="Owl Tree",
        narration="There he met a wise old owl named Oliver.",
        involved_characters=["Pip", "Oliver"],
        camera="close-up"
    )
    project.scenes = [s1, s2]
    
    # VisualBible
    vb_char = CharacterVisual(
        character_id="c1",
        canonical_description="A fluffy brown squirrel with big eyes",
        clothing="red hoodie",
        accessories=["acorn bucket"],
        style_notes="Always show him smiling."
    )
    vb_env = EnvironmentVisual(
        id="e1",
        name="Woods",
        description="A bright sunny pine forest.",
        vegetation="tall pine trees",
        lighting="morning sun rays"
    )
    project.visual_bible = VisualBible(
        characters=[vb_char],
        environments=[vb_env],
        style_guide=StyleGuide(rendering_style="watercolor illustration"),
        negative_rules=NegativePromptRules(global_negative="blurry, distorted hands")
    )
    
    return ProductionPackage(project=project)


def test_generator_creates_all_prompts(mock_production_package, tmp_path):
    """Verifies that all prompt types (character, background, narration, thumbnail, scenes) are generated."""
    generator = PromptPackageGenerator(output_dir=tmp_path)
    pkg = generator.generate(mock_production_package)
    
    assert len(pkg.files) == 6  # 4 required files + 2 scene files
    
    filenames = {f.name for f in pkg.files}
    expected_filenames = {"character.md", "background.md", "narration.md", "thumbnail.md", "scene_001.md", "scene_002.md"}
    assert filenames == expected_filenames
    
    # Verify file writing
    for filename in expected_filenames:
        written_file = tmp_path / filename
        assert written_file.exists()
        content = written_file.read_text(encoding="utf-8")
        assert content.strip()  # Assert it is not empty
        assert "TODO" not in content  # Verify no placeholder content


def test_validator_detects_empty_content():
    """Verifies validator raises error on empty prompt content."""
    validator = PromptPackageValidator()
    
    f1 = PromptFile(name="character.md", prompt_type=PromptType.CHARACTER, content="   ")
    f2 = PromptFile(name="thumbnail.md", prompt_type=PromptType.THUMBNAIL, content="Thumb spec")
    f3 = PromptFile(name="narration.md", prompt_type=PromptType.NARRATION, content="Voice spec")
    f4 = PromptFile(name="scene_001.md", prompt_type=PromptType.SCENE, content="Scene spec")
    
    with pytest.raises(PromptPackageValidationError) as exc:
        validator.validate(PromptPackage(files=[f1, f2, f3, f4]))
        
    assert "has empty content" in str(exc.value)


def test_validator_detects_duplicate_scene_prompts():
    """Verifies validator raises error on duplicate scene contents."""
    validator = PromptPackageValidator()
    
    # Scene content is identical
    f1 = PromptFile(name="character.md", prompt_type=PromptType.CHARACTER, content="Char spec")
    f2 = PromptFile(name="thumbnail.md", prompt_type=PromptType.THUMBNAIL, content="Thumb spec")
    f3 = PromptFile(name="narration.md", prompt_type=PromptType.NARRATION, content="Voice spec")
    f4 = PromptFile(name="scene_001.md", prompt_type=PromptType.SCENE, content="Duplicate prompt")
    f5 = PromptFile(name="scene_002.md", prompt_type=PromptType.SCENE, content="Duplicate prompt")
    
    with pytest.raises(PromptPackageValidationError) as exc:
        validator.validate(PromptPackage(files=[f1, f2, f3, f4, f5]))
        
    assert "Duplicate scene prompt content detected" in str(exc.value)


def test_validator_detects_missing_required_files():
    """Verifies validator raises error when character, narration, or thumbnail prompt is missing."""
    validator = PromptPackageValidator()
    
    # Missing character prompt
    f2 = PromptFile(name="thumbnail.md", prompt_type=PromptType.THUMBNAIL, content="Thumb spec")
    f3 = PromptFile(name="narration.md", prompt_type=PromptType.NARRATION, content="Voice spec")
    f4 = PromptFile(name="scene_001.md", prompt_type=PromptType.SCENE, content="Scene 1 spec")
    
    with pytest.raises(PromptPackageValidationError) as exc:
        validator.validate(PromptPackage(files=[f2, f3, f4]))
        
    assert "Missing required character prompt reference" in str(exc.value)
