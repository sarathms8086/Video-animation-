# Core Domain Data Models

This document details the Pydantic data schemas representing key application states within the AI Children's Story Video Automation Platform.

---

## 1. Hierarchy & Relationships

The models form a single unified hierarchical object rooted at **`Project`**:

```mermaid
classDiagram
    Project *-- Metadata
    Project *-- Story
    Project *-- Character : MASTER_LIST
    Project *-- Scene
    Project *-- Prompt
    Project *-- Asset
    Project *-- Narration
    Project *-- Output
    Story *-- Character : STORY_LIST
    Character *-- Appearance
```

---

## 2. Model Schema Definitions

### 📂 `Project`
The root state container passed between processing steps.
* `id` (`str`): Unique project ID.
* `created_at` (`datetime`): Timestamp of creation.
* `updated_at` (`datetime`): Timestamp of last modification.
* `source_url` (`str`): Original source video URL.
* `title` (`str`): General story project title.
* `language` (`str`): Language code (e.g. `en`).
* `metadata` (`Metadata`): YouTube metrics metadata.
* `story` (`Story`): Fully analyzed story metadata.
* `characters` (`List[Character]`): Master registry of character descriptions.
* `story_plan` (`StoryPlan`): The structural story production plan outline.
* `scenes` (`List[Scene]`): Extracted timeline story scenes.
* `visual_bible` (`VisualBible`): Master visual style and guidelines bible.
* `prompts` (`List[Prompt]`): Generated visual prompts.
* `assets` (`Asset`): File path arrays to output media files.
* `narration` (`Narration`): Text-to-speech narration targets.
* `output` (`Output`): References to finished products.
* `pipeline_state` (`str`): Current pipeline progress stage.
* `execution_history` (`List[Any]`): List of ExecutionContext logs.
* `last_completed_stage` (`str`): Last successfully completed stage.

---

### 📂 `Metadata`
YouTube parameters extracted on execution.
* `youtube_id` (`str`): YouTube video ID.
* `channel` (`str`): Publishing YouTube channel.
* `duration` (`int`): Video duration in seconds.
* `upload_date` (`str`): Publication date.
* `subtitle_language` (`str`): SRT language.
* `video_resolution` (`str`): Video resolution specifications.

---

### 📂 `Story`
Cleaned metadata representing analyzed script contents.
* `title` (`str`): Cleaned story title.
* `summary` (`str`): Cleaned brief narrative plot summary.
* `theme` (`str`): Narrative theme.
* `moral` (`str`): Moral takeaway.
* `target_age` (`str`): Target age group.
* `setting` (`str`): Main environmental settings.
* `genre` (`str`): Genre class.
* `tone` (`str`): Story atmosphere.
* `language` (`str`): Story language.
* `estimated_duration` (`str`): Target play duration.
* `characters` (`List[Character]`): List of characters appearing.
* `story_structure` (`str`): Act framework configuration.
* `story_arc` (`str`): Narrative arc progression details.
* `main_conflict` (`str`): Primary narrative problem.
* `resolution` (`str`): Character problem resolution.
* `learning_objectives` (`List[str]`): Targeted educational objectives.

---

### 📂 `Character`
Detailed profile representing a story character.
* `id` (`str`): Character identifier.
* `name` (`str`): Character name.
* `role` (`str`): Protagonist, antagonist, etc.
* `importance` (`str`): Main, Supporting, Background.
* `species` (`str`): Animal species.
* `gender` (`str`): Gender.
* `age_group` (`str`): Child, adult, etc.
* `personality` (`str`): Core personality traits.
* `appearance` (`Appearance`): Nested visual details.
* `clothing` (`str`): Standard outfits.
* `accessories` (`List[str]`): Held props or items.
* `primary_colors` (`List[str]`): Primary visual colors.
* `secondary_colors` (`List[str]`): Secondary supporting colors.
* `body_shape` (`str`): General body shape overview.
* `eye_color` (`str`): Eye color.
* `fur_color` (`str`): Fur color.
* `skin_color` (`str`): Skin color.
* `hair` (`str`): Hair descriptors.
* `facial_features` (`str`): Facial features details.
* `voice` (`str`): Voice traits.
* `speech_style` (`str`): Speech style patterns.
* `typical_expressions` (`List[str]`): Emotional expressions shown.
* `emotions` (`List[str]`): Dominant emotional states.
* `strengths` (`List[str]`): Character strengths.
* `weaknesses` (`List[str]`): Character flaws/weaknesses.
* `relationships` (`List[str]`): Relations to others.
* `first_appearance` (`str`): Scene where character first appears.
* `notes` (`str`): Prompting instructions.

---

### 📂 `Appearance`
Nested model detailing physical appearance.
* `head` (`str`): Visual style of head, face shape, or facial hair.
* `body` (`str`): Body shape, build, or proportions.
* `legs` (`str`): Legs and lower body characteristics.
* `hands` (`str`): Hands, paws, or claw details.
* `tail` (`str`): Tail features (e.g. fluffy, long, curly).
* `ears` (`str`): Ears size, shape, and style details.
* `nose` (`str`): Nose or muzzle shape.
* `eyes` (`str`): Eyes shape, style, and expression cues.
* `texture` (`str`): Texture details (e.g. furry, scaly, smooth).
* `height` (`str`): Height relative metrics.
* `weight` (`str`): Weight relative metrics.
* `silhouette` (`str`): Distinctive silhouette outline descriptor.

---

### 📂 `Scene`
Segmented narrative scenes timeline elements.
* `id` (`str`): Scene identifier.
* `sequence_number` (`int`): Chronological sequenced order number.
* `title` (`str`): Scene title.
* `purpose` (`str`): Narrative purpose of the scene.
* `summary` (`str`): Scene action summary.
* `narration` (`str`): Voiceover narration script.
* `dialogue` (`List[str]`): Dialogue text.
* `duration` (`int`): Timing in seconds.
* `location` (`str`): Specific location.
* `environment` (`str`): Physical surroundings details.
* `time_of_day` (`str`): Time of day visual setting.
* `mood` (`str`): Local scene mood.
* `emotional_beat` (`str`): Specific character/narrative emotional beat.
* `involved_characters` (`List[str]`): Names of characters participating.
* `actions` (`List[str]`): Physical action lists.
* `props` (`List[str]`): Key visible items or props.
* `continuity_notes` (`str`): Notes ensuring continuity.
* `transition` (`str`): Scene transition style.
* `camera_notes` (`str`): High level camera framing.

---

### 📂 `Prompt`
Visual generation parameters.
* `image_prompt` (`str`): Midjourney image prompt.
* `video_prompt` (`str`): Runway/Luma video prompt.
* `negative_prompt` (`str`): Negative modifiers.
* `style` (`str`): Target style guidelines.
* `quality` (`str`): Quality guidelines.

---

### 📂 `Asset`
Files and folders generated by the processing pipeline.
* `images` (`List[str]`): Local paths to scene drawings.
* `videos` (`List[str]`): Local paths to compiled animations.
* `audio` (`List[str]`): Local paths to narration files.
* `subtitles` (`List[str]`): Local paths to subtitle SRTs.
* `transcript` (`str`): Clean transcript text.

---

### 📂 `Narration`
Voice synthesis metrics.
* `narrator` (`str`): Voice synthesis speaker profile.
* `language` (`str`): Narration language.
* `script` (`str`): Formatted script input.
* `estimated_duration` (`int`): Timing in seconds.

---

### 📂 `Output`
Final deliverables paths.
* `markdown` (`str`): Story overview file.
* `json_path` (`str`): State JSON file.
* `pdf` (`str`): PDF booklet file.
* `final_video` (`str`): Finished MP4 video.

---

### 📂 `StoryPlan`
Production storyboard planning details.
* `title` (`str`): Production plan title.
* `estimated_scene_count` (`int`): Planned total number of scenes.
* `estimated_duration` (`int`): Planned total video duration in seconds.
* `pacing` (`str`): Narrative pacing style.
* `target_audience` (`str`): Targeted age group segment.
* `narrative_structure` (`str`): Narrative style pattern.
* `production_notes` (`str`): Director production guidelines.
* `scene_outline` (`List[SceneOutline]`): Chronological storyboard plans outline.

---

### 📂 `SceneOutline`
Chronological outline representing a single planned scene.
* `scene_number` (`int`): Sequenced scene index.
* `title` (`str`): Scene title label.
* `purpose` (`str`): Narrative purpose of the scene.
* `summary` (`str`): Short action summary.
* `estimated_duration` (`int`): Timing in seconds.
* `involved_characters` (`List[str]`): Involved character names list.
* `emotional_tone` (`str`): Emotional tone.
* `transition_to_next` (`str`): Scene transition style.

---

### 📂 `VisualBible`
The master visual style and consistency guidelines bible.
* `characters` (`List[CharacterVisual]`): Visual profiles of story characters.
* `environments` (`List[EnvironmentVisual]`): Visual profiles of recurring settings.
* `props` (`List[PropVisual]`): Visual profiles of key recurring objects.
* `style_guide` (`StyleGuide`): Global illustration and camera guides.
* `color_palette` (`ColorPalette`): Global color palettes and templates.
* `negative_rules` (`NegativePromptRules`): Global and localized negative prompt modifiers.
* `lighting` (`LightingProfile`): Style and temperatures guidelines.
* `camera` (`CameraStyle`): Allowed lenses, movement and angles guidelines.
* `animation` (`AnimationStyle`): Playback fps and motion guidelines.

---

### 📂 `CharacterVisual`
Canonical visual profile of a character in the Visual Bible.
* `character_id` (`str`): Referencing Character registry ID.
* `canonical_description` (`str`): Reusable physical description.
* `clothing` (`str`): Clothing guidelines.
* `accessories` (`List[str]`): Visual accessories list.
* `body_proportions` (`str`): Proportions descriptors.
* `colors` (`List[str]`): Visual colors.
* `expressions` (`List[str]`): Common emotional facial expressions.
* `pose_reference` (`str`): Standard character posture pose guide.
* `style_notes` (`str`): Special styling notes.
* `negative_rules` (`str`): Specific character-level negative prompt instructions.

---

### 📂 `EnvironmentVisual`
Visual profile of a recurring background environment.
* `id` (`str`): Unique environment ID.
* `name` (`str`): Environment name.
* `description` (`str`): Appearance visual description.
* `vegetation` (`str`): Plants, grass, foliage visual styles.
* `architecture` (`str`): Architecture styles present.
* `weather` (`str`): Climate visual conditions.
* `season` (`str`): Season visuals (e.g. spring, winter).
* `recurring_objects` (`List[str]`): Key recurring objects.
* `lighting` (`str`): Typical local lighting.
* `atmosphere` (`str`): Scene atmosphere/mood.

---

### 📂 `PropVisual`
Visual profile of recurring visual objects or assets.
* `id` (`str`): Prop reference identifier.
* `name` (`str`): Prop name.
* `description` (`str`): Physical description.
* `colors` (`List[str]`): Color palette.
* `materials` (`str`): Materials description.
* `recurring_rules` (`str`): Consistency rules.

---

### 📂 `StyleGuide`
Global style guidelines of the animated booklet.
* `animation_style` (`str`): Animation style.
* `rendering_style` (`str`): Target illustration style (e.g. watercolor).
* `aspect_ratio` (`str`): Target aspect ratio.
* `camera_language` (`str`): Camera language guidelines.
* `lens_style` (`str`): Camera lens profile settings.
* `shading` (`str`): Shading style.
* `color_theme` (`str`): Theme guidelines.

---

### 📂 `ProductionPackage`
The canonical immutable production snapshot of project outputs.
* `project` (`Project`): Underlying project model data.
* `metadata` (`ProductionMetadata`): Production package version metadata.
* `render_settings` (`RenderSettings`): Format and frame configuration dimensions.
* `asset_requirements` (`AssetRequirements`): Quantity targets of assets to synthesize.
* `generation_settings` (`GenerationSettings`): AI synthesizer providers selected.
* `export_settings` (`ExportSettings`): Final export codecs and parameters.
* `quality_targets` (`QualityTargets`): Quality compressions targets.
* `created_at` (`datetime`): Timestamps of package creation.
* `version` (`str`): Package version identifier.

---

### 📂 `ProductionMetadata`
Summary parameters matching package schema.
* `project_id` (`str`): Project reference ID.
* `title` (`str`): Project Title reference.
* `version` (`str`): Output schema version control.

---

### 📂 `RenderSettings`
Output visual frame sizing controls.
* `aspect_ratio` (`str`): Render aspect ratio.
* `resolution` (`str`): Target video dimensions resolution.
* `fps` (`int`): Target animation frames per second.

---

### 📂 `AssetRequirements`
Required counts of synthesised outputs.
* `image_count` (`int`): Count of scenes images required.
* `narration_count` (`int`): Count of scenes audio narrations required.
* `video_count` (`int`): Count of scenes video clips required.

---

### 📂 `GenerationSettings`
AI models synthesis providers configurations.
* `image_generation_provider` (`str`): Midjourney, Stable Diffusion, or DALL-E selection.
* `voice_generation_provider` (`str`): ElevenLabs, OpenAI Audio, or edge-tts selection.

---

### 📂 `ExportSettings`
Final encoding formatting targets.
* `output_format` (`str`): Final video file format.
* `include_subtitles` (`bool`): Embed subtitles track into video file.

---

### 📂 `QualityTargets`
Encoding targets values configurations.
* `video_bitrate` (`str`): Target video bitrate compression level.
* `audio_bitrate` (`str`): Target audio bitrate frequency level.
