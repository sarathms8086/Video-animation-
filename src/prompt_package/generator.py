import logging
from pathlib import Path
from typing import List, Optional, Any
from models import ProductionPackage, PromptPackage, PromptFile, PromptType, Scene

from prompt_package.templates import (
    CHARACTER_PROMPT_TEMPLATE,
    CHARACTER_SECTION_TEMPLATE,
    BACKGROUND_PROMPT_TEMPLATE,
    BACKGROUND_SECTION_TEMPLATE,
    NARRATION_PROMPT_TEMPLATE,
    THUMBNAIL_PROMPT_TEMPLATE,
    SCENE_PROMPT_TEMPLATE
)
from prompt_package.writer import PromptPackageWriter
from prompt_package.validator import PromptPackageValidator

logger = logging.getLogger(__name__)

class PromptPackageGenerator:
    """Orchestrates PromptPackage compilation, validation, and serialization."""

    def __init__(self, output_dir: Path | str | None = None):
        self.output_dir = Path(output_dir) if output_dir else Path("output/prompts")
        self.writer = PromptPackageWriter(self.output_dir)
        self.validator = PromptPackageValidator()

    def generate(self, package: ProductionPackage) -> PromptPackage:
        """Main orchestrator compiling all prompt files, validating them, writing to disk, and returning the PromptPackage.

        Args:
            package: Loaded ProductionPackage containing story metadata and Visual Bible.

        Returns:
            PromptPackage: Validated package structure.
        """
        logger.info("Starting Prompt Package Generator compilation sequence...")
        
        files: List[PromptFile] = []

        # 1. Character Prompt
        char_content = self.generate_character_prompt(package)
        files.append(PromptFile(
            name="character.md",
            prompt_type=PromptType.CHARACTER,
            content=char_content
        ))

        # 2. Background/Environment Prompt
        bg_content = self.generate_background_prompt(package)
        files.append(PromptFile(
            name="background.md",
            prompt_type=PromptType.BACKGROUND,
            content=bg_content
        ))

        # 3. Narration Prompt
        narration_content = self.generate_narration_prompt(package)
        files.append(PromptFile(
            name="narration.md",
            prompt_type=PromptType.NARRATION,
            content=narration_content
        ))

        # 4. Thumbnail Prompt
        thumbnail_content = self.generate_thumbnail_prompt(package)
        files.append(PromptFile(
            name="thumbnail.md",
            prompt_type=PromptType.THUMBNAIL,
            content=thumbnail_content
        ))

        # 5. Scene Prompts (One file per scene)
        scenes = package.project.scenes or []
        for idx, scene in enumerate(scenes):
            seq_num = idx + 1
            scene_content = self.generate_scene_prompt(package, scene, seq_num)
            files.append(PromptFile(
                name=f"scene_{seq_num:03d}.md",
                prompt_type=PromptType.SCENE,
                content=scene_content
            ))

        prompt_package = PromptPackage(files=files)

        # Validate the generated package
        self.validator.validate(prompt_package)

        # Write to disk
        self.writer.write(prompt_package)

        logger.info("Prompt Package Generator completed successfully.")
        return prompt_package

    def generate_character_prompt(self, package: ProductionPackage) -> str:
        """Compiles visual description prompt sections for all characters."""
        project = package.project
        visual_bible = project.visual_bible
        
        sections = []
        for char in project.characters:
            # Attempt to find matching Visual Bible profile
            visual_profile = None
            if visual_bible and visual_bible.characters:
                for vb_char in visual_bible.characters:
                    if vb_char.character_id == char.id or vb_char.character_id.lower() == char.name.lower():
                        visual_profile = vb_char
                        break

            # Gather attributes
            appearance = char.appearance
            head_detail = appearance.head if appearance and appearance.head else "standard style head"
            eyes_detail = appearance.eyes if appearance and appearance.eyes else (char.eye_color if char.eye_color else "expressive eyes")
            body_detail = appearance.body_shape if appearance and appearance.body_shape else (char.body_shape if char.body_shape else "symmetrical build")
            fur_detail = appearance.texture if appearance and appearance.texture else "clean textures"
            fur_color = char.fur_color if char.fur_color else "natural colors"
            facial_features = char.facial_features if char.facial_features else "none"
            clothing = char.clothing if char.clothing else "standard storytelling outfits"
            
            accessories = ", ".join(char.accessories) if char.accessories else "no accessories"
            colors = ", ".join(char.primary_colors + char.secondary_colors) if (char.primary_colors or char.secondary_colors) else "harmonious colors"
            expressions = ", ".join(char.typical_expressions) if char.typical_expressions else "varied emotional expressions"

            consistency_rules = visual_profile.style_notes if visual_profile and visual_profile.style_notes else "Maintain consistent colors, clothing style, and body proportions."
            negative_rules = visual_profile.negative_rules if visual_profile and visual_profile.negative_rules else "no text, no distorted limbs, no extra limbs, no clothing changes within sequence"
            pose_ref = visual_profile.pose_reference if visual_profile and visual_profile.pose_reference else "neutral standing posture, 3/4 view"
            canonical_desc = visual_profile.canonical_description if visual_profile and visual_profile.canonical_description else f"A detailed {char.species} character."

            sec = CHARACTER_SECTION_TEMPLATE.format(
                name=char.name,
                role=char.role,
                importance=char.importance,
                species=char.species,
                gender=char.gender if char.gender else "unknown gender",
                age_group=char.age_group if char.age_group else "young",
                head_detail=head_detail,
                eyes_detail=eyes_detail,
                body_detail=body_detail,
                fur_detail=fur_detail,
                fur_color=fur_color,
                facial_features=facial_features,
                clothing=clothing,
                accessories=accessories,
                colors=colors,
                expressions=expressions,
                consistency_rules=consistency_rules + f" Pose reference: {pose_ref}.",
                negative_rules=negative_rules
            )
            sections.append(sec)

        characters_content = "\n".join(sections) if sections else "No character profiles available."
        return CHARACTER_PROMPT_TEMPLATE.format(characters_content=characters_content)

    def generate_background_prompt(self, package: ProductionPackage) -> str:
        """Compiles reusable environment backdrop profiles."""
        project = package.project
        visual_bible = project.visual_bible

        sections = []
        if visual_bible and visual_bible.environments:
            for env in visual_bible.environments:
                recurring = ", ".join(env.recurring_objects) if env.recurring_objects else "none"
                sec = BACKGROUND_SECTION_TEMPLATE.format(
                    name=env.name,
                    description=env.description if env.description else "a scenic backdrop backdrop",
                    vegetation=env.vegetation if env.vegetation else "none",
                    architecture=env.architecture if env.architecture else "none",
                    weather=env.weather if env.weather else "clear weather",
                    season=env.season if env.season else "pleasant season",
                    recurring_objects=recurring,
                    lighting=env.lighting if env.lighting else "soft environmental lighting",
                    atmosphere=env.atmosphere if env.atmosphere else "peaceful atmosphere"
                )
                sections.append(sec)

        backgrounds_content = "\n".join(sections) if sections else "No background profiles configured."
        return BACKGROUND_PROMPT_TEMPLATE.format(backgrounds_content=backgrounds_content)

    def generate_narration_prompt(self, package: ProductionPackage) -> str:
        """Compiles pacing and vocal parameters for narration speech engines."""
        project = package.project
        story = project.story
        story_plan = project.story_plan
        narration = project.narration

        tone = story.tone if story and story.tone else "expressive, warm, and engaging storytelling voice"
        emotion = "gentle and emotional cadence"
        pacing = story_plan.pacing if story_plan and story_plan.pacing else "moderate pacing suitable for kids"
        target_age = story.target_age if story and story.target_age else (story_plan.target_audience if story_plan and story_plan.target_audience else "children")
        language = story.language if story and story.language else "English"

        return NARRATION_PROMPT_TEMPLATE.format(
            tone=tone,
            emotion=emotion,
            pacing=pacing,
            target_age=target_age,
            language=language
        )

    def generate_thumbnail_prompt(self, package: ProductionPackage) -> str:
        """Compiles widescreen visual thumbnail generation prompt specifications."""
        project = package.project
        visual_bible = project.visual_bible

        # Find main characters to feature
        main_chars = []
        for char in project.characters:
            if char.importance.lower() in ("main", "primary") or char.role.lower() == "protagonist":
                main_chars.append(char)
        if not main_chars and project.characters:
            main_chars.append(project.characters[0])

        thumbnail_characters = ", ".join([f"{c.name} (a friendly {c.species})" for c in main_chars]) if main_chars else "friendly story characters"
        
        # Get environment details
        setting = "a beautiful storytelling backdrop"
        if visual_bible and visual_bible.environments:
            setting = f"in {visual_bible.environments[0].name} ({visual_bible.environments[0].description})"
        elif story and story.setting:
            setting = f"in {story.setting}"

        thumbnail_subject = "An eye-catching, high-contrast emotional closeup scene depicting key characters showing surprise and joy."
        
        # Construct raw midjourney prompt string
        rendering_style = "watercolor animation"
        if visual_bible and visual_bible.style_guide and visual_bible.style_guide.rendering_style:
            rendering_style = visual_bible.style_guide.rendering_style

        char_descriptions = " ".join([f"{c.name} has {c.fur_color if c.fur_color else 'natural'} skin and wears {c.clothing if c.clothing else 'simple outfits'}." for c in main_chars])
        image_prompt_str = f"A highly clickable, bright, colorful YouTube video thumbnail. Pixar-quality 3D render {rendering_style} of {thumbnail_characters}. {char_descriptions} Set {setting}. Highly emotional facial expressions, closeup composition, dynamic dramatic lighting, shallow depth of field --ar 16:9"

        return THUMBNAIL_PROMPT_TEMPLATE.format(
            thumbnail_subject=thumbnail_subject,
            thumbnail_characters=thumbnail_characters,
            thumbnail_setting=setting,
            image_prompt_str=image_prompt_str
        )

    def generate_scene_prompt(self, package: ProductionPackage, scene: Scene, seq_num: int) -> str:
        """Compiles visual scene prompt specs for keyframe synthesis."""
        project = package.project
        visual_bible = project.visual_bible

        rendering_style = "watercolor style digital painting"
        if visual_bible and visual_bible.style_guide and visual_bible.style_guide.rendering_style:
            rendering_style = visual_bible.style_guide.rendering_style

        # Look up environment settings details
        env_details = f"setting of {scene.location}"
        if visual_bible and visual_bible.environments:
            for env in visual_bible.environments:
                if env.name.lower() in scene.location.lower() or scene.location.lower() in env.name.lower():
                    env_details = f"{env.name} ({env.description})"
                    break

        # involved characters list formatting
        chars_list = []
        for char_name in scene.involved_characters:
            # Match metadata visual details
            match_desc = ""
            for c in project.characters:
                if c.name.lower() == char_name.lower():
                    match_desc = f" ({c.gender if c.gender else ''} {c.species} in {c.clothing if c.clothing else 'outfits'})"
                    break
            chars_list.append(f"{char_name}{match_desc}")

        characters_str = ", and ".join(chars_list) if chars_list else "story characters"
        action_description = scene.narration if scene.narration else (scene.summary if scene.summary else "performing actions")
        lighting = scene.lighting if scene.lighting else "soft cinematic lighting"
        mood = scene.mood if scene.mood else "inspirational storytelling vibe"
        camera_setup = scene.camera if scene.camera else (scene.camera_notes if scene.camera_notes else "eye-level medium shot")
        
        global_negative = ""
        if visual_bible and visual_bible.negative_rules and visual_bible.negative_rules.global_negative:
            global_negative = visual_bible.negative_rules.global_negative
        else:
            global_negative = "text, signature, watermark, bad hands, low resolution, deformed limbs"

        # Midjourney raw prompt composition
        image_prompt = (
            f"{rendering_style} of {characters_str} {action_description} {env_details}. "
            f"{camera_setup}, {lighting} lighting, {mood} mood. --ar 16:9"
        )

        return SCENE_PROMPT_TEMPLATE.format(
            sequence_number=seq_num,
            title=scene.title if scene.title else f"Scene {seq_num}",
            image_prompt=image_prompt,
            environment=env_details,
            characters_list=characters_str,
            action_description=action_description,
            lighting=lighting,
            mood=mood,
            camera_setup=camera_setup,
            rendering_style=rendering_style,
            negative_prompt=global_negative
        )
