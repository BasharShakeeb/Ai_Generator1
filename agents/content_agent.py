"""
WebCraft AI — Content Agent
==============================
Generates marketing copy for each website section using chat completion.
"""

from webcraft_ai.agents.base_agent import BaseAgent
from webcraft_ai.config import ModelRegistry


class ContentAgent(BaseAgent):
    """
    Agent #4 — Content Generation.
    Uses an LLM to produce localized marketing text for every section.
    """

    def __init__(self):
        super().__init__("content_agent")

    def run(self, section_type: str, context: dict) -> dict:
        """Generate content for a given section type."""
        if section_type == "hero":
            return self.generate_hero_text(context)
        elif section_type in (
            "menu_grid", "featured_products", "courses_grid",
            "featured_cars", "inventory_grid", "listings_grid",
            "destinations_grid", "packages", "programs_grid",
            "portfolio_gallery", "projects_grid",
        ):
            return self.generate_items_list(section_type, context)
        elif section_type in ("about", "services_grid", "doctors_team", "trainers", "instructors"):
            return self.generate_descriptive_text(section_type, context)
        elif section_type in ("testimonials", "reviews"):
            return self.generate_testimonials(context)
        elif section_type in ("pricing", "pricing_table"):
            return self.generate_pricing(context)
        elif section_type == "stats_counter":
            return self.generate_stats(context)
        elif section_type in ("gallery",):
            return self.generate_gallery(context)
        elif section_type in ("booking_form", "contact_form", "agent_contact"):
            return self.generate_form_content(section_type, context)
        elif section_type in ("cta", "newsletter", "deals_banner"):
            return self.generate_cta(context)
        elif section_type in ("search_bar", "search_filter", "financing", "map_section", "sidebar"):
            return self.generate_generic_section(section_type, context)
        else:
            return self.generate_generic_section(section_type, context)

    # ── Hero Text ────────────────────────────────────────────────────

    def generate_hero_text(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        name = context.get("name", "Our Business")
        location = context.get("location", "")
        lang = context.get("language", "en")

        lang_instruction = "Write the response in Arabic." if lang == "ar" else ""

        prompt = (
            f"You are a professional marketing copywriter. "
            f"Write a compelling hero section for a {business_type} "
            f"called '{name}' in {location}. {lang_instruction}\n\n"
            f"Return ONLY valid JSON with exactly these keys: headline, subheadline, cta_text\n"
            f"Keep it concise and professional. No markdown, no explanation."
        )

        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION, prompt,
            max_tokens=200, temperature=0.7,
        )

        fallback = {
            "headline": f"Welcome to {name}",
            "subheadline": f"Your premier {business_type} in {location}",
            "cta_text": "Get Started",
        }
        return self._safe_json(result, fallback) if result else fallback

    # ── Items List ───────────────────────────────────────────────────

    def generate_items_list(self, section_type: str, context: dict) -> dict:
        business_type = context.get("type", "business")
        name = context.get("name", "")

        prompt = (
            f"Generate 6 items for a '{section_type}' section "
            f"of a {business_type} website called '{name}'.\n"
            f"Return ONLY valid JSON with key 'items', where each item has: "
            f"name, description, price (if applicable), category.\n"
            f"No markdown, no explanation."
        )

        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION, prompt,
            max_tokens=500, temperature=0.8,
        )
        return self._safe_json(result, {"items": []}) if result else {"items": []}

    # ── Descriptive Text ─────────────────────────────────────────────

    def generate_descriptive_text(self, section_type: str, context: dict) -> dict:
        business_type = context.get("type", "business")
        name = context.get("name", "Our Business")

        prompt = (
            f"Write a professional '{section_type}' section "
            f"for a {business_type} called '{name}'.\n"
            f"Return ONLY valid JSON with keys: title, description (2-3 sentences).\n"
            f"No markdown, no explanation."
        )

        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION, prompt,
            max_tokens=300, temperature=0.7,
        )

        fallback = {
            "title": section_type.replace("_", " ").title(),
            "description": f"Welcome to {name}.",
        }
        return self._safe_json(result, fallback) if result else fallback

    # ── Generic Section ──────────────────────────────────────────────

    def generate_generic_section(self, section_type: str, context: dict) -> dict:
        prompt = (
            f"Generate content for a '{section_type}' website section. "
            f"Context: {context}.\n"
            f"Return ONLY valid JSON with appropriate keys for this section type.\n"
            f"No markdown, no explanation."
        )

        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION, prompt,
            max_tokens=300, temperature=0.7,
        )

        fallback = {"title": section_type.replace("_", " ").title()}
        return self._safe_json(result, fallback) if result else fallback

    # ── Testimonials ─────────────────────────────────────────────────

    def generate_testimonials(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        name = context.get("name", "")
        lang = context.get("language", "en")
        lang_instruction = "Write the testimonials in Arabic." if lang == "ar" else ""

        prompt = (
            f"Generate 3 realistic customer testimonials for a {business_type} called '{name}'. "
            f"{lang_instruction}\n"
            f"Return ONLY valid JSON with key 'items', each item having: quote, author, role.\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=400, temperature=0.8)
        fallback = {"items": [
            {"quote": "Excellent service and quality!", "author": "Ahmed K.", "role": "Customer"},
            {"quote": "Highly recommended to everyone.", "author": "Sarah M.", "role": "Client"},
            {"quote": "Will definitely come back again!", "author": "Omar T.", "role": "Regular Customer"},
        ]}
        return self._safe_json(result, fallback) if result else fallback

    # ── Pricing ──────────────────────────────────────────────────────

    def generate_pricing(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        lang = context.get("language", "en")
        lang_instruction = "Write the plan names and descriptions in Arabic." if lang == "ar" else ""

        prompt = (
            f"Generate 3 pricing plans for a {business_type}. {lang_instruction}\n"
            f"Return ONLY valid JSON with key 'plans', each plan having: name, price (with currency symbol), description, features (list of 3 features), highlighted (bool).\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=500, temperature=0.7)
        fallback = {"plans": [
            {"name": "Basic", "price": "$29/mo", "description": "Perfect for getting started", "features": ["Feature 1", "Feature 2", "Feature 3"], "highlighted": False},
            {"name": "Pro", "price": "$79/mo", "description": "Best value for professionals", "features": ["Feature 1", "Feature 2", "Feature 3"], "highlighted": True},
            {"name": "Enterprise", "price": "$199/mo", "description": "For large organizations", "features": ["Feature 1", "Feature 2", "Feature 3"], "highlighted": False},
        ]}
        return self._safe_json(result, fallback) if result else fallback

    # ── Stats Counter ─────────────────────────────────────────────────

    def generate_stats(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        lang = context.get("language", "en")
        lang_instruction = "Write labels in Arabic." if lang == "ar" else ""

        prompt = (
            f"Generate 4 impressive stats for a {business_type}. {lang_instruction}\n"
            f"Return ONLY valid JSON with key 'stats', each stat having: value (e.g. '500+'), label.\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=200, temperature=0.7)
        fallback = {"stats": [
            {"value": "500+", "label": "Clients"},
            {"value": "1200+", "label": "Projects"},
            {"value": "50+", "label": "Team Members"},
            {"value": "98%", "label": "Satisfaction"},
        ]}
        return self._safe_json(result, fallback) if result else fallback

    # ── Gallery ───────────────────────────────────────────────────────

    def generate_gallery(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        lang = context.get("language", "en")
        lang_instruction = "Write labels in Arabic." if lang == "ar" else ""

        prompt = (
            f"Generate 6 gallery image descriptions for a {business_type}. {lang_instruction}\n"
            f"Return ONLY valid JSON with key 'items', each item having: caption, alt_text.\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=300, temperature=0.8)
        fallback = {"items": [{"caption": f"Image {i}", "alt_text": f"Gallery image {i}"} for i in range(1, 7)]}
        return self._safe_json(result, fallback) if result else fallback

    # ── Form Content ──────────────────────────────────────────────────

    def generate_form_content(self, section_type: str, context: dict) -> dict:
        business_type = context.get("type", "business")
        lang = context.get("language", "en")
        lang_instruction = "Write in Arabic." if lang == "ar" else ""

        is_booking = "booking" in section_type
        prompt = (
            f"Generate content for a {'booking' if is_booking else 'contact'} form section of a {business_type}. "
            f"{lang_instruction}\n"
            f"Return ONLY valid JSON with keys: title, subtitle, button_text, fields (list of field names like name/email/phone/date/message).\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=200, temperature=0.7)
        fallback = {
            "title": "Book Now" if is_booking else "Contact Us",
            "subtitle": "We'll get back to you shortly.",
            "button_text": "Submit",
            "fields": ["name", "email", "phone", "message"],
        }
        return self._safe_json(result, fallback) if result else fallback

    # ── CTA / Newsletter ──────────────────────────────────────────────

    def generate_cta(self, context: dict) -> dict:
        business_type = context.get("type", "business")
        lang = context.get("language", "en")
        lang_instruction = "Write in Arabic." if lang == "ar" else ""

        prompt = (
            f"Generate a compelling call-to-action section for a {business_type}. {lang_instruction}\n"
            f"Return ONLY valid JSON with keys: headline, subtext, button_text, button_href.\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(ModelRegistry.TEXT_GENERATION, prompt, max_tokens=150, temperature=0.8)
        fallback = {
            "headline": "Ready to Get Started?",
            "subtext": "Join thousands of satisfied customers today.",
            "button_text": "Get Started Now",
            "button_href": "#contact",
        }
        return self._safe_json(result, fallback) if result else fallback
