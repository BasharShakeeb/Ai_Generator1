"""
WebCraft AI — Design Agent
=============================
Selects color palettes, typography, and layout styles
based on the website intent and user preferences.
"""

from webcraft_ai.agents.base_agent import BaseAgent
from webcraft_ai.config import ModelRegistry

# ── Curated Palettes Per Industry ────────────────────────────────────

INDUSTRY_PALETTES = {
    "restaurant_website": [
        {"name": "Warm Elegance",  "colors": ["#1a1a2e", "#e94560", "#f5f5f5"], "mood": "elegant"},
        {"name": "Earthy Rustic",  "colors": ["#2c1810", "#d4a373", "#fefae0"], "mood": "rustic"},
        {"name": "Modern Fresh",   "colors": ["#0d1b2a", "#e07a5f", "#f2cc8f"], "mood": "modern"},
    ],
    "portfolio_website": [
        {"name": "Creative Dark",  "colors": ["#0f0f0f", "#6c63ff", "#ffffff"], "mood": "creative"},
        {"name": "Clean Minimal",  "colors": ["#1a1a1a", "#00b4d8", "#f8f9fa"], "mood": "minimal"},
        {"name": "Bold Accent",    "colors": ["#111827", "#f59e0b", "#fefefe"], "mood": "bold"},
    ],
    "ecommerce_store": [
        {"name": "Trust Blue",     "colors": ["#1b1b2f", "#e43f5a", "#f9f9f9"], "mood": "trustworthy"},
        {"name": "Luxury Gold",    "colors": ["#0a0a0a", "#c9a227", "#f5f5f5"], "mood": "luxury"},
        {"name": "Fresh Green",    "colors": ["#1b4332", "#52b788", "#f8f9fa"], "mood": "fresh"},
    ],
    "medical_clinic": [
        {"name": "Calm Blue",      "colors": ["#0077b6", "#48cae4", "#f8f9fa"], "mood": "calm"},
        {"name": "Clean White",    "colors": ["#023e8a", "#0096c7", "#ffffff"], "mood": "clean"},
        {"name": "Healing Green",  "colors": ["#2d6a4f", "#95d5b2", "#f5fdf8"], "mood": "healing"},
    ],
    "car_dealership": [
        {"name": "Power Red",      "colors": ["#0c0c1d", "#ff4757", "#f1f2f6"], "mood": "powerful"},
        {"name": "Sleek Dark",     "colors": ["#0a0a0a", "#2ec4b6", "#f0f0f0"], "mood": "sleek"},
        {"name": "Premium Navy",   "colors": ["#1b2838", "#e6b325", "#fafafa"], "mood": "premium"},
    ],
    "landing_page": [
        {"name": "Tech Blue",      "colors": ["#141e30", "#00c9ff", "#ffffff"], "mood": "modern"},
        {"name": "Startup Orange", "colors": ["#1a1a2e", "#ff6b6b", "#f8f8f8"], "mood": "bold"},
    ],
    "blog_platform": [
        {"name": "Writer Dark",    "colors": ["#2d3436", "#6c5ce7", "#fafafa"], "mood": "creative"},
    ],
    "education_platform": [
        {"name": "Academic Blue",  "colors": ["#1a1a40", "#e8630a", "#f5f5f5"], "mood": "modern"},
    ],
    "real_estate": [
        {"name": "Property Green", "colors": ["#1c2833", "#27ae60", "#ecf0f1"], "mood": "trustworthy"},
    ],
    "gym_fitness": [
        {"name": "Energy Orange",  "colors": ["#0a0a0a", "#ff6b35", "#f8f8f8"], "mood": "bold"},
    ],
    "travel_agency": [
        {"name": "Adventure Gold", "colors": ["#003049", "#f77f00", "#fcbf49"], "mood": "modern"},
    ],
    "photography_studio": [
        {"name": "Luxe Gold",      "colors": ["#111111", "#d4af37", "#fefefe"], "mood": "elegant"},
    ],
}

FONT_PAIRINGS = {
    "elegant":     ("Playfair Display", "Lato"),
    "modern":      ("Inter", "Open Sans"),
    "bold":        ("Montserrat", "Roboto"),
    "creative":    ("Poppins", "Nunito"),
    "minimal":     ("Outfit", "Inter"),
    "rustic":      ("Merriweather", "Source Sans Pro"),
    "luxury":      ("Cormorant Garamond", "Raleway"),
    "clean":       ("Nunito Sans", "Roboto"),
    "trustworthy": ("Roboto", "Open Sans"),
    "arabic":      ("Tajawal", "Cairo"),
}


class DesignAgent(BaseAgent):
    """Agent #6 — Design System."""

    def __init__(self):
        super().__init__("design_agent")

    def run(self, intent: str, lang: str = "en", mood: str | None = None) -> dict:
        palette = self._select_palette(intent, mood)
        fonts = self._select_fonts(lang, palette.get("mood", "modern"))
        layout = self._select_layout(intent)
        return {"palette": palette, "fonts": fonts, "layout": layout}

    def suggest_palettes(self, intent: str) -> list[dict]:
        return INDUSTRY_PALETTES.get(intent, INDUSTRY_PALETTES.get("landing_page"))

    def generate_custom_palette(self, description: str) -> dict:
        prompt = (
            f"You are a professional web designer. "
            f"Generate a color palette for: {description}.\n"
            f"Return ONLY valid JSON with keys: name, colors (array of 3 hex codes), mood.\n"
            f"No markdown, no explanation."
        )
        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION, prompt,
            max_tokens=150, temperature=0.7,
        )
        return self._safe_json(result, {
            "name": "Custom", "colors": ["#1a1a2e", "#6c63ff", "#f5f5f5"], "mood": "custom"
        })

    def _select_palette(self, intent: str, mood: str | None) -> dict:
        palettes = INDUSTRY_PALETTES.get(intent, INDUSTRY_PALETTES.get("landing_page"))
        if mood:
            for p in palettes:
                if p["mood"] == mood:
                    return p
        return palettes[0]

    def _select_fonts(self, lang: str, mood: str) -> dict:
        if lang == "ar":
            pair = FONT_PAIRINGS.get("arabic", ("Tajawal", "Cairo"))
        else:
            pair = FONT_PAIRINGS.get(mood, ("Inter", "Open Sans"))
        return {"primary": pair[0], "secondary": pair[1]}

    def _select_layout(self, intent: str) -> dict:
        layouts = {
            "restaurant_website": {"hero_layout": "fullscreen", "grid_columns": 3, "spacing": "relaxed"},
            "portfolio_website":  {"hero_layout": "split", "grid_columns": 3, "spacing": "compact"},
            "ecommerce_store":    {"hero_layout": "split", "grid_columns": 4, "spacing": "tight"},
            "car_dealership":     {"hero_layout": "fullscreen", "grid_columns": 3, "spacing": "relaxed"},
            "medical_clinic":     {"hero_layout": "split", "grid_columns": 3, "spacing": "relaxed"},
        }
        return layouts.get(intent, {"hero_layout": "centered", "grid_columns": 3, "spacing": "relaxed"})
