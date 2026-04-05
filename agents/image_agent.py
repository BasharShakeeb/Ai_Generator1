"""
WebCraft AI — Image Agent
===========================
Generates hero images, background images, and section visuals
using HF InferenceClient (FLUX.1 / Stable Diffusion).
"""

import os
import uuid

from webcraft_ai.agents.base_agent import BaseAgent
from webcraft_ai.config import Config, ModelRegistry


class ImageAgent(BaseAgent):
    """
    Agent #5 — Image Generation.
    Creates professional images for website sections via HF Inference.
    """

    def __init__(self):
        super().__init__("image_agent")
        os.makedirs(Config.GENERATED_ASSETS_DIR, exist_ok=True)

    def run(self, description: str, style: str = "hero") -> dict:
        """Generate an image based on a text description."""
        sd_prompt = self._build_prompt(description, style)

        try:
            image_bytes = self.generate_image(ModelRegistry.IMAGE_GENERATION, sd_prompt)

            filename = f"{uuid.uuid4()}.png"
            filepath = os.path.join(Config.GENERATED_ASSETS_DIR, filename)

            with open(filepath, "wb") as f:
                f.write(image_bytes)

            self.logger.info(f"Image generated: {filepath}")
            return {
                "image_path": filepath,
                "image_url": f"/static/generated/{filename}",
                "prompt_used": sd_prompt,
            }
        except Exception as e:
            self.logger.error(f"Image generation failed: {e}")
            return {
                "image_path": None,
                "image_url": None,
                "prompt_used": sd_prompt,
                "error": str(e),
            }

    def generate_section_images(self, schema: dict) -> list[dict]:
        """Generate images for all visual sections in a schema."""
        results = []
        intent = schema.get("intent", "website")
        title = schema.get("meta", {}).get("title", "Website")

        visual_sections = ["hero", "gallery", "featured_products",
                           "destinations_grid", "portfolio_gallery", "featured_cars"]

        for page in schema.get("pages", []):
            for section in page.get("sections", []):
                if section["type"] in visual_sections:
                    desc = f"{title} - {section['type'].replace('_', ' ')} for {intent.replace('_', ' ')}"
                    result = self.run(desc, style=section["type"])
                    result["section_id"] = section["section_id"]
                    results.append(result)
        return results

    def _build_prompt(self, description: str, style: str) -> str:
        style_modifiers = {
            "hero": "cinematic wide-angle, dramatic lighting, professional commercial photography",
            "gallery": "high-quality photography, well-lit, sharp focus",
            "featured_products": "product photography, clean white background, studio lighting",
            "featured_cars": "automotive photography, dramatic lighting, showroom quality",
        }
        modifier = style_modifiers.get(style, "professional photography, high quality")
        return f"{description}, {modifier}, modern minimalist, 4K, photorealistic, no text, no watermark"
