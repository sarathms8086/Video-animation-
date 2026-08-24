import logging
import re
from pathlib import Path
from typing import List, Dict, Any
from models import (
    PromptPackage, OptimizedPromptPackage, OptimizedPrompt, PromptFile,
    PromptType, ProductionPackage, ImageSettings
)
from prompt_optimizer.validator import PromptOptimizerValidator
from prompt_optimizer.writer import OptimizedPromptPackageWriter

logger = logging.getLogger(__name__)

class PromptOptimizationEngine:
    """Optimizes base visual prompts into descriptive, production-grade rendering prompts."""

    def __init__(self, ai_engine: Any = None, output_dir: Path | str | None = None):
        self.ai_engine = ai_engine
        self.output_dir = Path(output_dir) if output_dir else Path("output/prompts")
        self.validator = PromptOptimizerValidator()
        self.writer = OptimizedPromptPackageWriter(self.output_dir)

    def optimize(
        self,
        prompt_package: PromptPackage,
        production_package: ProductionPackage
    ) -> OptimizedPromptPackage:
        """Executes prompt optimization on a PromptPackage using Visual Bible guidelines.

        Args:
            prompt_package: Base generated prompts.
            production_package: Loaded ProductionPackage containing visual rules.

        Returns:
            OptimizedPromptPackage: Serialized and validated optimized package.
        """
        logger.info("Starting Prompt Optimization Engine sequence (TASK-019)...")

        # 1. Build ImageSettings
        style = "Pixar 3D style"
        if production_package.project.visual_bible and production_package.project.visual_bible.style_guide:
            style = production_package.project.visual_bible.style_guide.rendering_style or style

        image_settings = ImageSettings(
            aspect_ratio="16:9",
            resolution="1920x1080",
            style=style,
            quality="High"
        )

        # 2. Build Reusable Negative Prompt
        neg_rules = []
        if production_package.project.visual_bible and production_package.project.visual_bible.negative_rules:
            if production_package.project.visual_bible.negative_rules.global_negative:
                neg_rules.append(production_package.project.visual_bible.negative_rules.global_negative)
            if production_package.project.visual_bible.negative_rules.character_negative:
                neg_rules.append(production_package.project.visual_bible.negative_rules.character_negative)
        
        # Standard quality & character consistency negative rules
        neg_rules.append("text, watermark, signature, logo, letters, words, low quality, bad hands, extra limbs, deformed body, cropped faces, blurry, artifacts, character appearance drift, clothing color change, distorted anatomy")
        negative_prompt = ", ".join(filter(None, neg_rules))

        optimized_files: List[OptimizedPrompt] = []

        # 3. Gather Visual Bible Context for LLM
        vb_context = self._compile_visual_bible_context(production_package)

        # 4. Loop & Optimize files
        for f in prompt_package.files:
            opt_name = f.name.replace(".md", "_optimized.md")
            logger.info(f"Optimizing prompt file: {f.name} -> {opt_name}")
            
            optimized_content = self._optimize_content(f, vb_context, negative_prompt, style)
            
            optimized_files.append(OptimizedPrompt(
                name=opt_name,
                prompt_type=f.prompt_type,
                content=optimized_content,
                original_name=f.name
            ))

        opt_package = OptimizedPromptPackage(
            files=prompt_package.files,
            optimized_files=optimized_files,
            negative_prompt=negative_prompt,
            image_settings=image_settings
        )

        # Validate
        self.validator.validate(opt_package, production_package)

        # Write to disk
        self.writer.write(opt_package)

        logger.info("Prompt Optimization Engine execution completed successfully.")
        return opt_package

    def _compile_visual_bible_context(self, production_package: ProductionPackage) -> str:
        """Aggregates Visual Bible character, environment, and style rules for the LLM."""
        project = production_package.project
        visual_bible = project.visual_bible
        
        context_parts = []
        
        if visual_bible:
            if visual_bible.style_guide:
                context_parts.append(f"Global Art Direction: {visual_bible.style_guide.rendering_style}")
            if visual_bible.characters:
                context_parts.append("Character Visual References:")
                for c in visual_bible.characters:
                    context_parts.append(
                        f"- Character ID: {c.character_id}\n"
                        f"  Visual Description: {c.canonical_description}\n"
                        f"  Clothing/Style: {c.clothing}\n"
                        f"  Style Notes: {c.style_notes}"
                    )
            if visual_bible.environments:
                context_parts.append("Environment Visual References:")
                for e in visual_bible.environments:
                    context_parts.append(
                        f"- Location Name: {e.name}\n"
                        f"  Description: {e.description}\n"
                        f"  Lighting Guide: {e.lighting}\n"
                        f"  Atmosphere: {e.atmosphere}"
                    )
        
        return "\n".join(context_parts) if context_parts else "No Visual Bible context configured."

    def _optimize_content(
        self,
        original_file: PromptFile,
        vb_context: str,
        negative_prompt: str,
        rendering_style: str
    ) -> str:
        """Performs visual prompt optimization using hybrid LLM or deterministic rule-based fallback."""
        
        # 1. Attempt LLM optimization if AI Engine is configured
        if self.ai_engine:
            try:
                variables = {
                    "prompt_type": original_file.prompt_type.value,
                    "original_prompt": original_file.content,
                    "visual_bible_context": vb_context
                }
                
                logger.info(f"Invoking LLM for prompt optimization of '{original_file.name}'...")
                
                # Execute template-driven prompt optimization
                # Returns raw text string optimized prompt
                # Note: AIEngine execute method returns a BaseModel, so let's call raw completion or use AIEngine
                # Wait, AIEngine.execute expects a response_model.
                # Since we want raw text, we can execute directly via self.ai_engine.ai_provider.generate_text
                # OR we can parse it as a string wrapper model. Let's see: we can construct a dummy prompt template or invoke generator text!
                # Actually, let's call self.ai_engine.ai_provider.generate_text directly to get the raw optimized markdown string!
                prompt_template = (
                    "You are a professional visual prompt optimization AI engine.\n"
                    "Your task is to take a base storytelling visual prompt and optimize it into a highly descriptive, cinematic, and detailed prompt suitable for high-end AI image generators (like Midjourney, DALL-E 3, and Stable Diffusion XL).\n"
                    "To generate a production-quality prompt (not just a simple scene description), you must integrate:\n"
                    "- Character Bible descriptions for any characters involved (ensuring visual consistency).\n"
                    "- Visual Bible details including global art direction/rendering style.\n"
                    "- Scene description events, actions, and emotions.\n"
                    "- Camera angle and camera composition setup.\n"
                    "- Lighting conditions (cinematic lighting, time of day, shadows).\n"
                    "- Environment/setting details (foliage, atmospheric depth, volumetric mood).\n"
                    "- Consistency across scenes (maintaining character features, colors, clothes).\n\n"
                    "Enhance the prompt by combining all these components into a unified, rich descriptive text. "
                    "Maintain style consistency (e.g. Pixar 3D style, watercolors, or as configured).\n\n"
                    "Ensure your output follows the original markdown structure, but replace the content of **Prompt** with the production-quality enriched visual prompt.\n\n"
                    f"Category: {original_file.prompt_type.value}\n"
                    f"Original Prompt Content:\n{original_file.content}\n\n"
                    f"Visual Bible Context:\n{vb_context}\n\n"
                    "Optimized Markdown Content:\n"
                )
                
                optimized_text = self.ai_engine.ai_provider.generate_text(
                    prompt=prompt_template,
                    temperature=0.3
                )
                
                if optimized_text and optimized_text.strip():
                    return self._clean_optimized_text(optimized_text)
                    
            except Exception as e:
                logger.warning(
                    f"LLM prompt optimization for '{original_file.name}' failed: {e}. "
                    f"Falling back to rule-based deterministic enhancement."
                )

        # 2. Rule-based Deterministic Optimization Fallback
        # This parses and enriches the base prompt content programmatically
        content = original_file.content
        
        # Common quality modifiers
        quality_triggers = (
            f"Volumetric atmospheric depth, highly detailed visual texture, "
            f"cinematic lighting, soft focus background, {rendering_style} art direction, "
            f"award-winning composition"
        )
        
        if original_file.prompt_type == PromptType.SCENE:
            # Locate raw Prompt string line
            # E.g. **Prompt**: watercolor illustration of Pip...
            prompt_match = re.search(r'(\*\*Prompt\*\*:)(.*)', content)
            if prompt_match:
                prefix = prompt_match.group(1)
                raw_prompt = prompt_match.group(2).strip()
                
                # Extract scene details from content
                env_match = re.search(r'- \*\*Environment Setting\*\*:\s*(.*)', content)
                lighting_match = re.search(r'- \*\*Lighting\*\*:\s*(.*)', content)
                mood_match = re.search(r'- \*\*Mood\*\*:\s*(.*)', content)
                camera_match = re.search(r'- \*\*Camera Angle/Setup\*\*:\s*(.*)', content)
                
                env_val = env_match.group(1).strip() if env_match else "natural environment"
                lighting_val = lighting_match.group(1).strip() if lighting_match else "cinematic lighting"
                mood_val = mood_match.group(1).strip() if mood_match else "expressive emotion"
                camera_val = camera_match.group(1).strip() if camera_match else "medium shot"
                
                # Build enhanced visual prompt
                enhanced_prompt = (
                    f"{raw_prompt}, environment: {env_val}, lighting: {lighting_val}, "
                    f"atmosphere: {mood_val}, camera setup: {camera_val}, "
                    f"style consistency: {rendering_style}, {quality_triggers}."
                )
                content = content.replace(prompt_match.group(0), f"{prefix} {enhanced_prompt}")

            # Append negative prompt to the markdown section
            neg_match = re.search(r'(- \*\*Negative Prompt\*\*:)(.*)', content)
            if neg_match:
                prefix = neg_match.group(1)
                content = content.replace(neg_match.group(0), f"{prefix} {negative_prompt}")
            else:
                content += f"\n- **Negative Prompt**: {negative_prompt}\n"

        elif original_file.prompt_type == PromptType.THUMBNAIL:
            # Locate image prompt string block if present
            # E.g. Pixar-quality 3D render...
            # Enhance clickability, lighting, and composition
            content += f"\n\n- **Optimized Prompt Enhancers**: {quality_triggers}, vibrant high-contrast color scheme, dynamic eye-catching composition."
            content = content.replace(
                "- **Negative Prompt**: Text, words, letters, signatures, watermark, logo, low quality, dark mood.",
                f"- **Negative Prompt**: {negative_prompt}"
            )
            
        elif original_file.prompt_type == PromptType.CHARACTER:
            content += f"\n\n- **Optimized Consistency Rules**: Match colors, clothing, and proportions perfectly in every scene. Art Style: {rendering_style}. Negative: {negative_prompt}"
            
        elif original_file.prompt_type == PromptType.BACKGROUND:
            content += f"\n\n- **Optimized Backdrop Quality**: Volumetric mist, detailed environment vegetation textures, realistic atmospheric light dispersion."
            
        elif original_file.prompt_type == PromptType.NARRATION:
            # Narration instructions are text-to-speech directions, keep styling changes minimal but clear
            content += f"\n- **Vocal Style**: Expressive, child-friendly cadence, clear enunciation."

        return content

    def _clean_optimized_text(self, text: str) -> str:
        """Cleans and strips LLM wrappers, backticks, or preamble text to return clean markdown."""
        text = text.strip()
        # Remove starting/ending code blocks like ```markdown ... ```
        if text.startswith("```"):
            lines = text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        # Remove any leading preamble that does not start with #
        if not text.startswith("#"):
            sharp_idx = text.find("#")
            if sharp_idx != -1:
                text = text[sharp_idx:].strip()
        return text

