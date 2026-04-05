"""
WebCraft AI — Orchestrator
=============================
The central coordinator that manages the full pipeline.
Receives a user prompt and orchestrates all agents in sequence:

  User Prompt
      │
      ├─►  NLP Agent      → intent object
      ├─►  Design Agent   → palette + fonts
      ├─►  Schema Agent   → full site schema
      ├─►  Content Agent  → section content
      ├─►  Image Agent    → hero/background images
      ├─►  Code Agent     → HTML + CSS + JS
      └─►  Export Agent   → ZIP / base64 package
"""

import time
import logging

from webcraft_ai.agents.nlp_agent import NLPAgent
from webcraft_ai.agents.schema_agent import SchemaAgent
from webcraft_ai.agents.code_agent import CodeAgent
from webcraft_ai.agents.content_agent import ContentAgent
from webcraft_ai.agents.image_agent import ImageAgent
from webcraft_ai.agents.design_agent import DesignAgent
from webcraft_ai.agents.export_agent import ExportAgent

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Coordinates all agents for the WebCraft AI pipeline.
    Supports both full pipeline runs and individual agent calls.
    """

    def __init__(self):
        self.nlp_agent = NLPAgent()
        self.schema_agent = SchemaAgent()
        self.code_agent = CodeAgent()
        self.content_agent = ContentAgent()
        self.image_agent = ImageAgent()
        self.design_agent = DesignAgent()
        self.export_agent = ExportAgent()

    # ═══════════════════════════════════════════════════════════════
    # Full Pipeline
    # ═══════════════════════════════════════════════════════════════

    def run_full_pipeline(self, prompt: str, generate_images: bool = False) -> dict:
        """
        Execute the complete pipeline: prompt → website package.
        Returns all intermediate results for transparency.
        """
        pipeline_start = time.time()
        steps = {}

        # ── Step 1: NLP Analysis ─────────────────────────────────────
        logger.info("═══ Step 1/6: NLP Analysis ═══")
        t = time.time()
        intent_obj = self.nlp_agent.run(prompt)
        steps["nlp"] = {"duration_ms": _ms(t), "result": intent_obj}

        # ── Step 2: Design Selection ─────────────────────────────────
        logger.info("═══ Step 2/6: Design Selection ═══")
        t = time.time()
        design = self.design_agent.run(
            intent_obj["intent"],
            lang=intent_obj["detected_language"],
        )
        steps["design"] = {"duration_ms": _ms(t), "result": design}

        # Apply design choices to intent object (for schema builder)
        intent_obj["_design"] = design

        # ── Step 3: Schema Building ──────────────────────────────────
        logger.info("═══ Step 3/6: Schema Building ═══")
        t = time.time()
        schema = self.schema_agent.run(intent_obj)

        # Override schema colors/fonts with design agent's choices
        schema["meta"]["color_palette"] = design["palette"]["colors"]
        schema["meta"]["font_primary"] = design["fonts"]["primary"]
        schema["meta"]["font_secondary"] = design["fonts"]["secondary"]

        steps["schema"] = {"duration_ms": _ms(t), "site_id": schema["site_id"]}

        # ── Step 4: Content Generation ───────────────────────────────
        logger.info("═══ Step 4/6: Content Generation ═══")
        t = time.time()
        content_context = {
            "type": intent_obj["intent"].replace("_", " "),
            "name": schema["meta"]["title"],
            "location": ", ".join(intent_obj["entities"].get("locations", [])),
            "language": intent_obj["detected_language"],
        }

        # Generate content for ALL sections, not just hero
        for page in schema["pages"]:
            for section in page["sections"]:
                section_type = section["type"]
                if section_type == "footer":
                    continue  # footer is handled by the template statically

                logger.info(f"Generating content for section: {section_type}")
                content = self.content_agent.run(section_type, content_context)

                if section_type == "hero":
                    # Add CTA button wrapper for hero
                    if "cta_text" in content:
                        content["cta_button"] = {
                            "text": content["cta_text"],
                            "href": "#contact",
                        }

                section["content"] = content

        steps["content"] = {"duration_ms": _ms(t)}

        # ── Step 5: Image Generation (optional) ──────────────────────
        if generate_images:
            logger.info("═══ Step 5/6: Image Generation ═══")
            t = time.time()
            images = self.image_agent.generate_section_images(schema)
            # Inject image URLs back into the relevant sections
            image_map = {img["section_id"]: img["image_url"] for img in images if img.get("image_url")}
            for page in schema["pages"]:
                for section in page["sections"]:
                    if section["section_id"] in image_map:
                        section["content"]["image_url"] = image_map[section["section_id"]]
            steps["images"] = {"duration_ms": _ms(t), "count": len(images), "results": images}
        else:
            logger.info("═══ Step 5/6: Image Generation — SKIPPED ═══")
            steps["images"] = {"skipped": True}

        # ── Step 6: Code Generation ──────────────────────────────────
        logger.info("═══ Step 6/6: Code Generation ═══")
        t = time.time()
        code = self.code_agent.run(schema)
        steps["code"] = {"duration_ms": _ms(t)}

        # ── Final Result ─────────────────────────────────────────────
        total_ms = _ms(pipeline_start)
        logger.info(f"═══ Pipeline complete in {total_ms}ms ═══")

        return {
            "status": "success",
            "total_duration_ms": total_ms,
            "site_id": schema["site_id"],
            "intent": intent_obj,
            "schema": schema,
            "code": code,
            "steps": steps,
            "export_url": f"/api/export/{schema['site_id']}",
        }

    # ═══════════════════════════════════════════════════════════════
    # Individual Agent Access
    # ═══════════════════════════════════════════════════════════════

    def analyze_prompt(self, prompt: str) -> dict:
        """Run only the NLP agent."""
        return self.nlp_agent.run(prompt)

    def build_schema(self, intent_obj: dict) -> dict:
        """Run only the Schema agent."""
        return self.schema_agent.run(intent_obj)

    def generate_code(self, schema: dict) -> dict:
        """Run only the Code agent."""
        return self.code_agent.run(schema)

    def generate_content(self, section_type: str, context: dict) -> dict:
        """Run only the Content agent."""
        return self.content_agent.run(section_type, context)

    def generate_image(self, description: str, style: str = "hero") -> dict:
        """Run only the Image agent."""
        return self.image_agent.run(description, style)

    def get_design(self, intent: str, lang: str = "en", mood: str = None) -> dict:
        """Run only the Design agent."""
        return self.design_agent.run(intent, lang, mood)

    def refine_site(self, schema: dict, change_prompt: str) -> dict:
        """Refine an existing site based on a change request."""
        refined_intent = self.nlp_agent.run(f"Modify this: {change_prompt}")
        updated_schema = self.schema_agent.refine(schema, refined_intent)
        code = self.code_agent.run(updated_schema)
        return {
            "status": "success",
            "updated_schema": updated_schema,
            "code": code,
        }

    def export_site(self, code: dict, assets: list = None, format: str = "zip") -> dict:
        """Run only the Export agent."""
        return self.export_agent.run(code, assets, format)


def _ms(start: float) -> int:
    """Calculate elapsed milliseconds."""
    return round((time.time() - start) * 1000)
