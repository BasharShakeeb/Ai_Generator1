"""
WebCraft AI — Schema Agent
============================
Converts the NLP intent object into a complete, structured JSON schema
that describes every page, section, component, and style of the website.
"""

import uuid
from datetime import datetime, timezone

from webcraft_ai.agents.base_agent import BaseAgent

# ── Intent → Template Mapping ────────────────────────────────────────

INTENT_TEMPLATES = {
    "restaurant_website": {
        "sections": ["hero", "menu_grid", "booking_form", "gallery", "testimonials", "footer"],
        "colors": ["#1a1a2e", "#e94560", "#f5f5f5"],
        "fonts": ["Tajawal", "Cairo"],
        "nav_links": ["home", "menu", "booking", "gallery", "contact"],
    },
    "portfolio_website": {
        "sections": ["hero", "about", "projects_grid", "skills", "testimonials", "contact_form", "footer"],
        "colors": ["#0f0f0f", "#6c63ff", "#ffffff"],
        "fonts": ["Inter", "Poppins"],
        "nav_links": ["home", "about", "projects", "skills", "contact"],
    },
    "ecommerce_store": {
        "sections": ["hero", "featured_products", "categories", "deals_banner", "newsletter", "footer"],
        "colors": ["#1b1b2f", "#e43f5a", "#f9f9f9"],
        "fonts": ["Rubik", "Open Sans"],
        "nav_links": ["home", "products", "categories", "deals", "cart"],
    },
    "landing_page": {
        "sections": ["hero", "features", "how_it_works", "pricing", "cta", "footer"],
        "colors": ["#141e30", "#00c9ff", "#ffffff"],
        "fonts": ["Outfit", "Inter"],
        "nav_links": ["home", "features", "pricing", "contact"],
    },
    "blog_platform": {
        "sections": ["header", "featured_post", "posts_grid", "sidebar", "newsletter", "footer"],
        "colors": ["#2d3436", "#6c5ce7", "#fafafa"],
        "fonts": ["Merriweather", "Source Sans Pro"],
        "nav_links": ["home", "articles", "categories", "about", "subscribe"],
    },
    "medical_clinic": {
        "sections": ["hero", "services_grid", "doctors_team", "booking_form", "testimonials", "footer"],
        "colors": ["#0077b6", "#48cae4", "#f8f9fa"],
        "fonts": ["Tajawal", "Noto Sans Arabic"],
        "nav_links": ["home", "services", "doctors", "appointments", "contact"],
    },
    "education_platform": {
        "sections": ["hero", "courses_grid", "instructors", "stats_counter", "testimonials", "cta", "footer"],
        "colors": ["#1a1a40", "#e8630a", "#f5f5f5"],
        "fonts": ["Nunito", "Roboto"],
        "nav_links": ["home", "courses", "instructors", "pricing", "enroll"],
    },
    "real_estate": {
        "sections": ["hero", "search_bar", "listings_grid", "map_section", "agent_contact", "footer"],
        "colors": ["#1c2833", "#27ae60", "#ecf0f1"],
        "fonts": ["Raleway", "Lato"],
        "nav_links": ["home", "listings", "map", "agents", "contact"],
    },
    "car_dealership": {
        "sections": ["hero", "featured_cars", "inventory_grid", "search_filter", "financing", "contact_form", "footer"],
        "colors": ["#0c0c1d", "#ff4757", "#f1f2f6"],
        "fonts": ["Montserrat", "Roboto"],
        "nav_links": ["home", "inventory", "financing", "about", "contact"],
    },
    "gym_fitness": {
        "sections": ["hero", "programs_grid", "trainers", "pricing_table", "gallery", "cta", "footer"],
        "colors": ["#0a0a0a", "#ff6b35", "#f8f8f8"],
        "fonts": ["Oswald", "Roboto Condensed"],
        "nav_links": ["home", "programs", "trainers", "pricing", "join"],
    },
    "travel_agency": {
        "sections": ["hero", "destinations_grid", "packages", "gallery", "reviews", "booking_form", "footer"],
        "colors": ["#003049", "#f77f00", "#fcbf49"],
        "fonts": ["Poppins", "Quicksand"],
        "nav_links": ["home", "destinations", "packages", "reviews", "book"],
    },
    "photography_studio": {
        "sections": ["hero", "portfolio_gallery", "services_grid", "about", "pricing", "contact_form", "footer"],
        "colors": ["#111111", "#d4af37", "#fefefe"],
        "fonts": ["Playfair Display", "Lato"],
        "nav_links": ["home", "portfolio", "services", "about", "contact"],
    },
}


class SchemaAgent(BaseAgent):
    """
    Agent #2 — Schema Builder.
    Takes an intent object from the NLP Agent and produces
    a complete site schema (JSON) ready for code generation.
    """

    def __init__(self):
        super().__init__("schema_agent")

    def run(self, intent_obj: dict) -> dict:
        """Build the full site schema from an intent object."""

        intent = intent_obj.get("intent", "landing_page")
        entities = intent_obj.get("entities", {})
        lang = intent_obj.get("detected_language", "en")
        template = INTENT_TEMPLATES.get(intent, INTENT_TEMPLATES["landing_page"])

        site_id = str(uuid.uuid4())
        direction = "rtl" if lang == "ar" else "ltr"

        schema = {
            "site_id": site_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "intent": intent,
            "meta": {
                "title": self._build_title(entities, intent),
                "lang": lang,
                "direction": direction,
                "color_palette": template["colors"],
                "font_primary": template["fonts"][0],
                "font_secondary": template["fonts"][1] if len(template["fonts"]) > 1 else template["fonts"][0],
                "seo": {
                    "description": intent_obj.get("rewritten_prompt", ""),
                    "keywords": entities.get("misc", []) + entities.get("locations", []),
                    "og_image": None,
                },
            },
            "pages": [self._build_home_page(template, lang)],
            "components": {
                "navbar": {
                    "sticky": True,
                    "logo": True,
                    "links": template["nav_links"],
                    "mobile_menu": True,
                }
            },
            "assets": {
                "images": [],
                "icons": "heroicons",
            },
        }

        self.logger.info(f"Schema built: site_id={site_id}, intent={intent}, sections={len(template['sections'])}")
        return schema

    def refine(self, existing_schema: dict, refinement_intent: dict) -> dict:
        """
        Refine an existing schema based on user feedback.
        Merges changes without rebuilding from scratch.
        """
        # Update meta if language changed
        new_lang = refinement_intent.get("detected_language")
        if new_lang and new_lang != existing_schema["meta"]["lang"]:
            existing_schema["meta"]["lang"] = new_lang
            existing_schema["meta"]["direction"] = "rtl" if new_lang == "ar" else "ltr"

        # Update title if new entities found
        new_entities = refinement_intent.get("entities", {})
        if new_entities.get("organizations") or new_entities.get("locations"):
            existing_schema["meta"]["title"] = self._build_title(
                new_entities, existing_schema.get("intent", "landing_page")
            )

        # Update SEO description
        if refinement_intent.get("rewritten_prompt"):
            existing_schema["meta"]["seo"]["description"] = refinement_intent["rewritten_prompt"]

        return existing_schema

    # ── Helpers ──────────────────────────────────────────────────────

    def _build_title(self, entities: dict, intent: str) -> str:
        orgs = entities.get("organizations", [])
        locs = entities.get("locations", [])
        if orgs and locs:
            return f"{orgs[0]} — {locs[0]}"
        elif orgs:
            return orgs[0]
        # Fallback: humanize intent
        return intent.replace("_", " ").title()

    def _build_home_page(self, template: dict, lang: str) -> dict:
        sections = []
        for i, section_type in enumerate(template["sections"]):
            sections.append({
                "section_id": f"{section_type}-{i + 1:02d}",
                "type": section_type,
                "order": i + 1,
                "content": {},
                "style": {},
            })
        return {
            "page_id": "home",
            "slug": "/",
            "title": "الرئيسية" if lang == "ar" else "Home",
            "sections": sections,
        }
