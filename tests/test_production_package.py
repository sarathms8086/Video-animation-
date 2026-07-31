import pytest
from pathlib import Path

# Ensure src/ and production/ are in the import path
import sys
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))
production_dir = src_dir / "production"
if str(production_dir) not in sys.path:
    sys.path.append(str(production_dir))

from models import (
    Project, Story, Character, StoryPlan, Scene, VisualBible,
    StyleGuide, AnimationStyle
)
from production import ProductionPackageBuilder, ProductionPackageError

@pytest.fixture
def builder():
    return ProductionPackageBuilder()

@pytest.fixture
def valid_project():
    story = Story(title="Foxy Adventures", summary="A fox explores the woods.")
    char = Character(id="c1", name="Foxy")
    plan = StoryPlan(title="Foxy Adventures Plan")
    scene = Scene(id="s1", sequence_number=1, title="Scene 1")
    
    style_guide = StyleGuide(aspect_ratio="4:3")
    animation = AnimationStyle(frame_rate="30fps")
    vb = VisualBible(style_guide=style_guide, animation=animation)

    return Project(
        id="proj123",
        story=story,
        characters=[char],
        story_plan=plan,
        scenes=[scene],
        visual_bible=vb
    )

def test_production_package_build_success(builder, valid_project):
    """Verifies successful package builds update render settings and asset requirements counts."""
    pkg = builder.build(valid_project)
    
    assert pkg.metadata.project_id == "proj123"
    assert pkg.metadata.title == "Foxy Adventures"
    assert pkg.render_settings.aspect_ratio == "4:3"
    assert pkg.render_settings.fps == 30
    assert pkg.asset_requirements.image_count == 1
    assert pkg.asset_requirements.narration_count == 1
    assert pkg.asset_requirements.video_count == 1
    assert pkg.project == valid_project

def test_production_package_missing_story(builder, valid_project):
    """Verifies that missing story metadata triggers a validation error."""
    valid_project.story = None
    with pytest.raises(ProductionPackageError) as exc:
        builder.build(valid_project)
    assert "Story profile" in str(exc.value)

def test_production_package_missing_characters(builder, valid_project):
    """Verifies that empty character list triggers a validation error."""
    valid_project.characters = []
    with pytest.raises(ProductionPackageError) as exc:
        builder.build(valid_project)
    assert "character bible" in str(exc.value)

def test_production_package_missing_story_plan(builder, valid_project):
    """Verifies that missing story plan outline triggers a validation error."""
    valid_project.story_plan = None
    with pytest.raises(ProductionPackageError) as exc:
        builder.build(valid_project)
    assert "StoryPlan storyboard" in str(exc.value)

def test_production_package_missing_scenes(builder, valid_project):
    """Verifies that empty scenes list triggers a validation error."""
    valid_project.scenes = []
    with pytest.raises(ProductionPackageError) as exc:
        builder.build(valid_project)
    assert "timeline Scenes" in str(exc.value)

def test_production_package_missing_visual_bible(builder, valid_project):
    """Verifies that missing visual bible style guide triggers a validation error."""
    valid_project.visual_bible = None
    with pytest.raises(ProductionPackageError) as exc:
        builder.build(valid_project)
    assert "VisualBible style guide" in str(exc.value)
