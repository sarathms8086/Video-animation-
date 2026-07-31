from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field


class Metadata(BaseModel):
    """Contains YouTube platform-specific video details."""
    youtube_id: str = Field(default="", description="The unique YouTube video ID.")
    channel: str = Field(default="", description="The YouTube channel name publishing the video.")
    duration: int = Field(default=0, description="The video duration in seconds.")
    upload_date: str = Field(default="", description="The video upload date (YYYYMMDD).")
    subtitle_language: str = Field(default="", description="Language of downloaded subtitles.")
    video_resolution: str = Field(default="", description="Video resolution specification.")

class Appearance(BaseModel):
    """Visual style/appearance characteristics of a character."""
    head: str = Field(default="", description="Visual style of head, face shape, or facial hair.")
    body: str = Field(default="", description="Body shape, build, or proportions.")
    legs: str = Field(default="", description="Legs and lower body characteristics.")
    hands: str = Field(default="", description="Hands, paws, or claw details.")
    tail: str = Field(default="", description="Tail features (e.g. fluffy, long, curly).")
    ears: str = Field(default="", description="Ears size, shape, and style details.")
    nose: str = Field(default="", description="Nose or muzzle shape.")
    eyes: str = Field(default="", description="Eyes shape, style, and expression cues.")
    texture: str = Field(default="", description="Texture details (e.g., furry, scaly, smooth).")
    height: str = Field(default="", description="Height relative metrics (e.g., short, tall, medium).")
    weight: str = Field(default="", description="Weight or build relative metrics.")
    silhouette: str = Field(default="", description="Character's distinctive silhouette outline descriptor.")
    # Legacy fields
    fur_color: str = Field(default="", description="Fur color or skin tone description.")
    eye_color: str = Field(default="", description="Color of eyes.")
    body_shape: str = Field(default="", description="Body posture or overall shape details.")
    hairstyle: str = Field(default="", description="Hairstyle or head details.")

class Character(BaseModel):
    """Highly detailed profile of a story character (Character Bible entry)."""
    id: str = Field(default="", description="Unique identifier for the character.")
    name: str = Field(default="", description="Name of the character.")
    role: str = Field(default="", description="Role in story (e.g. Protagonist, Helper, Antagonist).")
    importance: str = Field(default="", description="Importance in story (e.g. Main, Supporting, Background).")
    species: str = Field(default="", description="Species type (e.g. Squirrel, Deer, Bear).")
    gender: str = Field(default="", description="Gender category.")
    age_group: str = Field(default="", description="Age group (e.g. Child, Young Adult, Elder).")
    personality: str = Field(default="", description="Key personality traits descriptor.")
    appearance: Optional[Appearance] = Field(default=None, description="Detailed visual appearance metrics.")
    clothing: str = Field(default="", description="Clothing or outfits worn.")
    accessories: List[str] = Field(default_factory=list, description="Accessories used or carried.")
    primary_colors: List[str] = Field(default_factory=list, description="Primary colors of character (e.g. ['orange', 'red']).")
    secondary_colors: List[str] = Field(default_factory=list, description="Secondary color palette.")
    body_shape: str = Field(default="", description="General body shape description.")
    eye_color: str = Field(default="", description="Color of eyes.")
    fur_color: str = Field(default="", description="Color of fur.")
    skin_color: str = Field(default="", description="Color of skin.")
    hair: str = Field(default="", description="Hair descriptors.")
    facial_features: str = Field(default="", description="Distinctive facial details.")
    voice: str = Field(default="", description="Voice characteristics (pitch, tone).")
    speech_style: str = Field(default="", description="Speech style patterns (e.g. fast, stuttering).")
    typical_expressions: List[str] = Field(default_factory=list, description="Emotional facial expressions commonly shown.")
    emotions: List[str] = Field(default_factory=list, description="Dominant emotional states throughout story.")
    strengths: List[str] = Field(default_factory=list, description="Key character strengths.")
    weaknesses: List[str] = Field(default_factory=list, description="Key character flaws/weaknesses.")
    relationships: List[str] = Field(default_factory=list, description="Relationships with other characters.")
    first_appearance: str = Field(default="", description="Scene where character first appears.")
    notes: str = Field(default="", description="Extra design or prompting notes.")
    # Legacy fields
    colors: List[str] = Field(default_factory=list, description="Primary color palette associated with the character.")
    expressions: List[str] = Field(default_factory=list, description="Emotional facial expressions commonly shown.")

class CharacterList(BaseModel):
    """Pydantic model representing an array wrapper of Character objects."""
    characters: List[Character] = Field(default_factory=list, description="List of characters.")

class Scene(BaseModel):
    """Detailed metadata representing a distinct story scene."""
    id: str = Field(default="", description="Unique identifier for the scene.")
    sequence_number: int = Field(default=0, description="Chronological sequenced order number.")
    title: str = Field(default="", description="Title or header of the scene.")
    purpose: str = Field(default="", description="Narrative purpose of the scene.")
    summary: str = Field(default="", description="Brief summary of what happens in the scene.")
    narration: str = Field(default="", description="Scripted voiceover text for the narrator.")
    dialogue: List[str] = Field(default_factory=list, description="Spoken dialogue strings in this scene.")
    duration: int = Field(default=0, description="Estimated scene duration in seconds.")
    location: str = Field(default="", description="Location context (e.g., stream, woods).")
    environment: str = Field(default="", description="Environment detail settings.")
    time_of_day: str = Field(default="", description="Time of day visual setting.")
    mood: str = Field(default="", description="Atmosphere or emotional mood of the scene.")
    emotional_beat: str = Field(default="", description="Specific character or narrative emotional beat.")
    involved_characters: List[str] = Field(default_factory=list, description="Names of characters participating in this scene.")
    actions: List[str] = Field(default_factory=list, description="Chronological character actions.")
    props: List[str] = Field(default_factory=list, description="Key visible items or props.")
    continuity_notes: str = Field(default="", description="Notes ensuring continuity across scene visual transitions.")
    transition: str = Field(default="", description="Transition method description.")
    camera_notes: str = Field(default="", description="High level camera directions.")
    # Legacy fields
    characters: List[str] = Field(default_factory=list, description="Names of characters participating in this scene.")
    camera: str = Field(default="", description="Camera framing and movement (e.g. close-up, panning).")
    lighting: str = Field(default="", description="Lighting directions (e.g. bright morning sunlight).")
    sound_effects: List[str] = Field(default_factory=list, description="Sound effects played during the scene.")

class SceneList(BaseModel):
    """Pydantic model representing an array wrapper of Scene objects."""
    scenes: List[Scene] = Field(default_factory=list, description="List of generated scenes.")

class Prompt(BaseModel):
    """Image and video generative model prompt instructions."""
    image_prompt: str = Field(default="", description="Generated descriptive text prompt for image creators.")
    video_prompt: str = Field(default="", description="Optional generated text prompt for video creation models.")
    negative_prompt: str = Field(default="", description="Elements to exclude from output generation.")
    style: str = Field(default="", description="Visual style target (e.g., watercolor, 3D render).")
    quality: str = Field(default="", description="Quality modifiers (e.g. highly detailed, 4k).")

class Asset(BaseModel):
    """Media assets generated throughout the pipeline."""
    images: List[str] = Field(default_factory=list, description="Local file paths to generated scene images.")
    videos: List[str] = Field(default_factory=list, description="Local file paths to generated video segments.")
    audio: List[str] = Field(default_factory=list, description="Local file paths to narration or music audio.")
    subtitles: List[str] = Field(default_factory=list, description="Local file paths to subtitle srt outputs.")
    transcript: str = Field(default="", description="Clean transcript text.")

class Narration(BaseModel):
    """Voiceover narration script specifications."""
    narrator: str = Field(default="", description="Narrator description or target voice ID.")
    language: str = Field(default="", description="Target speech language.")
    script: str = Field(default="", description="Raw script formatting used by speech engines.")
    estimated_duration: int = Field(default=0, description="Estimated speech timing in seconds.")

class Output(BaseModel):
    """Platform final outputs references."""
    markdown: str = Field(default="", description="Path to generated story summary document.")
    json_path: str = Field(default="", description="Path to generated settings JSON dump.")
    pdf: str = Field(default="", description="Path to exported PDF layout booklet.")
    final_video: str = Field(default="", description="Path to finished rendered MP4 video file.")

class Story(BaseModel):
    """The overall structural story context details."""
    title: str = Field(default="", description="Title of the story.")
    summary: str = Field(default="", description="Brief summary of the narrative plot.")
    theme: str = Field(default="", description="The underlying thematic concept.")
    moral: str = Field(default="", description="The lesson or moral takeaway.")
    target_age: str = Field(default="", description="Target age audience range.")
    setting: str = Field(default="", description="The main background settings/environments.")
    genre: str = Field(default="", description="The style and genre class of the story.")
    tone: str = Field(default="", description="The mood and tone of narration.")
    language: str = Field(default="", description="The language of the story.")
    estimated_duration: str = Field(default="", description="Estimated playback length.")
    characters: List[Character] = Field(default_factory=list, description="List of characters appearing in the story.")
    story_structure: str = Field(default="", description="Format of narrative structure used.")
    story_arc: str = Field(default="", description="Outline of narrative progression arc.")
    main_conflict: str = Field(default="", description="The primary conflict or driving problem.")
    resolution: str = Field(default="", description="The final resolution of the main conflict.")
    learning_objectives: List[str] = Field(default_factory=list, description="Target education topics or vocabulary goals.")

class SceneOutline(BaseModel):
    """Chronological planned outline segment of a single scene."""
    scene_number: int = Field(default=0, description="Sequenced scene positioning.")
    title: str = Field(default="", description="Scene title outline.")
    purpose: str = Field(default="", description="Narrative purpose of the scene.")
    summary: str = Field(default="", description="Brief action overview summary.")
    estimated_duration: int = Field(default=0, description="Estimated scene duration in seconds.")
    involved_characters: List[str] = Field(default_factory=list, description="Names of characters involved.")
    emotional_tone: str = Field(default="", description="Tone or emotional state of this scene.")
    transition_to_next: str = Field(default="", description="Transition method descriptor.")

class StoryPlan(BaseModel):
    """Master production storyboard plan details."""
    title: str = Field(default="", description="Title of the story production plan.")
    estimated_scene_count: int = Field(default=0, description="Planned total scene numbers.")
    estimated_duration: int = Field(default=0, description="Planned total video duration in seconds.")
    pacing: str = Field(default="", description="Planned narrative pacing style.")
    target_audience: str = Field(default="", description="Planned target age segment.")
    narrative_structure: str = Field(default="", description="Underlying structural style class.")
    production_notes: str = Field(default="", description="Special director production guidelines.")
    scene_outline: List[SceneOutline] = Field(default_factory=list, description="Chronological storyboard plans list.")

class CharacterVisual(BaseModel):
    """Canonical visual reference profile of a character in the Visual Bible."""
    character_id: str = Field(default="", description="Matching Character ID reference.")
    canonical_description: str = Field(default="", description="Canonical physical description.")
    clothing: str = Field(default="", description="Consistent clothing or outfits description.")
    accessories: List[str] = Field(default_factory=list, description="List of visual accessories.")
    body_proportions: str = Field(default="", description="Proportions details.")
    colors: List[str] = Field(default_factory=list, description="Primary visual color codes.")
    expressions: List[str] = Field(default_factory=list, description="Common visual expressions.")
    pose_reference: str = Field(default="", description="Standard character posture pose guide.")
    style_notes: str = Field(default="", description="Special styling or artist design notes.")
    negative_rules: str = Field(default="", description="Specific character-level negative prompt instructions.")

class EnvironmentVisual(BaseModel):
    """Visual profile of a recurring environment or background scene setting."""
    id: str = Field(default="", description="Unique environment visual reference ID.")
    name: str = Field(default="", description="Environment name.")
    description: str = Field(default="", description="Detailed appearance visual descriptors.")
    vegetation: str = Field(default="", description="Plants, leaves, or flora styles present.")
    architecture: str = Field(default="", description="Buildings or structural elements present.")
    weather: str = Field(default="", description="Typical weather visual conditions.")
    season: str = Field(default="", description="Current season style indicator.")
    recurring_objects: List[str] = Field(default_factory=list, description="List of key recurring elements.")
    lighting: str = Field(default="", description="Typical environmental lighting.")
    atmosphere: str = Field(default="", description="Atmosphere or scene mood visual indicators.")

class PropVisual(BaseModel):
    """Visual profile of key recurring visual objects or assets."""
    id: str = Field(default="", description="Prop reference identifier.")
    name: str = Field(default="", description="Prop name.")
    description: str = Field(default="", description="Physical description of the item.")
    colors: List[str] = Field(default_factory=list, description="Prop color palette details.")
    materials: str = Field(default="", description="Materials construction guide.")
    recurring_rules: str = Field(default="", description="Consistency rules for this object.")

class StyleGuide(BaseModel):
    """Global style guidelines of the animated booklet product."""
    animation_style: str = Field(default="", description="Target animation style.")
    rendering_style: str = Field(default="", description="Target rendering/illustration style (e.g. watercolor).")
    aspect_ratio: str = Field(default="", description="Target rendering aspect ratio.")
    camera_language: str = Field(default="", description="Global camera language parameters.")
    lens_style: str = Field(default="", description="Camera lens properties (e.g. soft focus).")
    shading: str = Field(default="", description="Target shading profile (e.g. cel shading).")
    color_theme: str = Field(default="", description="Color themes guidelines.")

class ColorPalette(BaseModel):
    """Visual color themes constraints."""
    primary_colors: List[str] = Field(default_factory=list, description="Primary visual colors list.")
    secondary_colors: List[str] = Field(default_factory=list, description="Secondary visual colors list.")
    accent_colors: List[str] = Field(default_factory=list, description="Accent coloring list.")
    notes: str = Field(default="", description="Coloring notes instructions.")

class NegativePromptRules(BaseModel):
    """Global and localized negative formatting constraints."""
    global_negative: str = Field(default="", description="Global negative descriptors strings.")
    character_negative: str = Field(default="", description="Character specific negative parameters.")
    notes: str = Field(default="", description="Negative prompt compilation rules.")

class LightingProfile(BaseModel):
    """Lighting styling profiles."""
    style: str = Field(default="", description="Lighting style layout.")
    purity: str = Field(default="", description="Lighting cleanliness level.")
    color_temperature: str = Field(default="", description="Target lighting temperature.")

class CameraStyle(BaseModel):
    """Camera properties specifications."""
    lens: str = Field(default="", description="Lens style.")
    movement: str = Field(default="", description="Allowed camera movements.")
    angles: List[str] = Field(default_factory=list, description="Allowed camera viewing angles.")

class AnimationStyle(BaseModel):
    """Animation motion parameters."""
    frame_rate: str = Field(default="", description="Target playback frame rate.")
    motion_type: str = Field(default="", description="Allowed motion styles.")
    notes: str = Field(default="", description="Animation notes.")

class VisualBible(BaseModel):
    """The master visual guide booklet containing stylistic guidelines."""
    characters: List[CharacterVisual] = Field(default_factory=list, description="Character visual profiles registry.")
    environments: List[EnvironmentVisual] = Field(default_factory=list, description="Environment visual profiles registry.")
    props: List[PropVisual] = Field(default_factory=list, description="Recurring props registry.")
    style_guide: Optional[StyleGuide] = Field(default=None, description="Global style guidelines.")
    color_palette: Optional[ColorPalette] = Field(default=None, description="Allowed color palettes.")
    negative_rules: Optional[NegativePromptRules] = Field(default=None, description="Negative generation modifiers.")
    lighting: Optional[LightingProfile] = Field(default=None, description="Lighting profiles.")
    camera: Optional[CameraStyle] = Field(default=None, description="Allowed camera behaviors.")
    animation: Optional[AnimationStyle] = Field(default=None, description="Allowed animation motions.")

class Project(BaseModel):
    """Root model tracking the overall automation context state."""
    id: str = Field(default="", description="Unique identifier for the project (often youtube ID).")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last modification timestamp.")
    source_url: str = Field(default="", description="Original YouTube video url.")
    title: str = Field(default="", description="The general title of the project.")
    language: str = Field(default="", description="Project speech language context.")
    metadata: Optional[Metadata] = Field(default=None, description="Metadata details from youtube extractor.")
    story: Optional[Story] = Field(default=None, description="Analyzed structural story context.")
    characters: List[Character] = Field(default_factory=list, description="Master profiles of all story characters.")
    story_plan: Optional[StoryPlan] = Field(default=None, description="The structural story plan.")
    scenes: List[Scene] = Field(default_factory=list, description="Sequential story scenes.")
    visual_bible: Optional[VisualBible] = Field(default=None, description="The generated visual guidelines booklet.")
    prompts: List[Prompt] = Field(default_factory=list, description="Visual prompts matching scenes chronologically.")
    assets: Optional[Asset] = Field(default=None, description="Generated intermediate file assets.")
    narration: Optional[Narration] = Field(default=None, description="Narration voice settings details.")
    output: Optional[Output] = Field(default=None, description="Finished product files.")
    
    # State tracking metrics
    pipeline_state: str = Field(default="INITIALIZED", description="Current execution stage of the project pipeline.")
    execution_history: List[Any] = Field(default_factory=list, description="Chronological execution logs context list.")
    last_completed_stage: Optional[str] = Field(default=None, description="Last completed pipeline stage.")

class ProductionMetadata(BaseModel):
    """Compilation parameters matching the structural Production Package."""
    project_id: str = Field(default="", description="Unique Project ID reference.")
    title: str = Field(default="", description="Story Title reference.")
    version: str = Field(default="1.0.0", description="Production package version control.")

class RenderSettings(BaseModel):
    """Output visual frame sizing controls."""
    aspect_ratio: str = Field(default="16:9", description="Render aspect ratio constraint.")
    resolution: str = Field(default="1920x1080", description="Target video resolution.")
    fps: int = Field(default=24, description="Target animation frame rate.")

class AssetRequirements(BaseModel):
    """Production asset counts targets."""
    image_count: int = Field(default=0, description="Required count of images to synthesize.")
    narration_count: int = Field(default=0, description="Required count of audio voiceover segments to synthesize.")
    video_count: int = Field(default=0, description="Required count of video clips to synthesize.")

class PromptReferences(BaseModel):
    """Prompt reference variables matching global styles."""
    global_style: str = Field(default="", description="Style guide references guidelines.")
    global_negative: str = Field(default="", description="Negative prompt instructions guidelines.")

class GenerationSettings(BaseModel):
    """Providers constraints mapping visual and audio synthetics."""
    image_generation_provider: str = Field(default="midjourney", description="Target image generation provider.")
    voice_generation_provider: str = Field(default="elevenlabs", description="Target voice generation provider.")

class ExportSettings(BaseModel):
    """Output codecs formats guidelines."""
    output_format: str = Field(default="mp4", description="Output video codec/format.")
    include_subtitles: bool = Field(default=True, description="Enable embedding subtitles in output stream.")

class QualityTargets(BaseModel):
    """Target bitrates guidelines."""
    video_bitrate: str = Field(default="8Mbps", description="Target video bitrate compression.")
    audio_bitrate: str = Field(default="192kbps", description="Target audio bitrate.")

class ProductionPackage(BaseModel):
    """Aggregated immutable canonical production-ready output compilation."""
    project: Project = Field(description="The underlying Project model data.")
    metadata: ProductionMetadata = Field(default_factory=ProductionMetadata)
    render_settings: RenderSettings = Field(default_factory=RenderSettings)
    asset_requirements: AssetRequirements = Field(default_factory=AssetRequirements)
    generation_settings: GenerationSettings = Field(default_factory=GenerationSettings)
    export_settings: ExportSettings = Field(default_factory=ExportSettings)
    quality_targets: QualityTargets = Field(default_factory=QualityTargets)
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Package creation timestamp.")
    version: str = Field(default="1.0.0", description="Production package schema version.")
