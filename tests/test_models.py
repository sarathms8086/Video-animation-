import json
from datetime import datetime
import pytest
from pydantic import ValidationError

# Ensure src/ is in the import path
import sys
from pathlib import Path
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

from models import (
    Project,
    Metadata,
    Appearance,
    Character,
    Scene,
    Prompt,
    Asset,
    Narration,
    Output,
    Story
)

def test_model_nested_instantiation():
    """Test standard instantiation and validation of the root Project model with nested child objects."""
    metadata = Metadata(
        youtube_id="btwD1eHl9kE",
        channel="Bubblenest Stories",
        duration=240,
        upload_date="20260729",
        subtitle_language="en",
        video_resolution="1080p"
    )
    
    appearance = Appearance(
        fur_color="red-orange",
        eye_color="black",
        body_shape="small",
        hairstyle="spiky",
        height="short",
        texture="fluffy"
    )

    character = Character(
        id="char_01",
        name="Pip",
        role="Protagonist",
        species="Squirrel",
        gender="Male",
        age_group="Child",
        personality="Clever, but fearful of bridges",
        appearance=appearance,
        clothing="Green tiny vest",
        colors=["red", "green"],
        accessories=["acorn cookie bag"],
        expressions=["scared", "joyful"],
        voice="squeaky",
        relationships=["Daisy"]
    )

    story = Story(
        title="Pip's Bridge Adventure",
        summary="A story about bravery.",
        theme="Bravery",
        moral="Take one small step.",
        characters=[character]
    )

    project = Project(
        id="proj_01",
        source_url="https://youtube.com/watch?v=btwD1eHl9kE",
        title="Brave Pip Story",
        language="en",
        metadata=metadata,
        story=story,
        characters=[character]
    )

    assert project.id == "proj_01"
    assert project.metadata.youtube_id == "btwD1eHl9kE"
    assert project.story.title == "Pip's Bridge Adventure"
    assert len(project.characters) == 1
    assert project.characters[0].appearance.fur_color == "red-orange"

def test_serialization_methods():
    """Verify standard Pydantic model serialization and deserialization APIs work."""
    metadata = Metadata(youtube_id="test_id", duration=120)
    project = Project(id="p1", metadata=metadata)

    # test model_dump()
    data_dict = project.model_dump()
    assert isinstance(data_dict, dict)
    assert data_dict["id"] == "p1"
    assert data_dict["metadata"]["youtube_id"] == "test_id"
    assert data_dict["metadata"]["duration"] == 120

    # test model_dump_json()
    data_json = project.model_dump_json()
    assert isinstance(data_json, str)
    parsed_json = json.loads(data_json)
    assert parsed_json["id"] == "p1"
    assert parsed_json["metadata"]["youtube_id"] == "test_id"

    # test model_validate()
    validated_project = Project.model_validate(data_dict)
    assert isinstance(validated_project, Project)
    assert validated_project.id == "p1"
    assert validated_project.metadata.youtube_id == "test_id"

    # test model_validate_json()
    validated_from_json = Project.model_validate_json(data_json)
    assert isinstance(validated_from_json, Project)
    assert validated_from_json.id == "p1"
    assert validated_from_json.metadata.youtube_id == "test_id"

def test_validation_errors():
    """Verify validation triggers error exceptions on wrong type inputs."""
    # duration must be an integer, passing dictionary to trigger validation error
    with pytest.raises(ValidationError):
        Metadata(duration={"hours": 1})
