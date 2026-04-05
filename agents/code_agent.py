"""
WebCraft AI — Code Agent
==========================
Generates deployable HTML, CSS, and JavaScript from a JSON site schema.
Uses Jinja2 templates as the backbone + AI for dynamic/custom components.
"""

from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from webcraft_ai.agents.base_agent import BaseAgent
from webcraft_ai.config import Config, ModelRegistry


class CodeAgent(BaseAgent):
    """
    Agent #3 — Code Generation.
    Converts a JSON schema into HTML + CSS + JS files.
    """

    def __init__(self):
        super().__init__("code_agent")
        self.jinja_env = Environment(
            loader=FileSystemLoader(Config.TEMPLATES_DIR),
            autoescape=False,
        )

    def run(self, schema: dict) -> dict:
        """
        Generate all code files for a site.
        Returns: {"html": str, "css": str, "js": str}
        """
        html = self.generate_html(schema)
        css = self.generate_css(schema)
        js = self.generate_js(schema)

        return {"html": html, "css": css, "js": js}

    # ── HTML Generation ──────────────────────────────────────────────

    def generate_html(self, schema: dict) -> str:
        """Generate HTML from Jinja2 template matching the intent."""
        intent = schema.get("intent", "landing_page")

        # Try intent-specific template, fall back to generic
        try:
            template = self.jinja_env.get_template(f"{intent}.html.j2")
        except TemplateNotFound:
            self.logger.warning(f"No template for '{intent}', using generic")
            template = self.jinja_env.get_template("generic.html.j2")

        return template.render(schema=schema)

    # ── CSS Generation ───────────────────────────────────────────────

    def generate_css(self, schema: dict) -> str:
        """Generate CSS with design tokens from the schema palette."""
        meta = schema.get("meta", {})
        palette = meta.get("color_palette", ["#1a1a2e", "#e94560", "#f5f5f5"])
        direction = meta.get("direction", "ltr")
        font_primary = meta.get("font_primary", "Inter")
        font_secondary = meta.get("font_secondary", "sans-serif")

        primary = palette[0] if len(palette) > 0 else "#1a1a2e"
        secondary = palette[1] if len(palette) > 1 else "#e94560"
        bg = palette[2] if len(palette) > 2 else "#f5f5f5"

        tokens = f"""/* ═══════════════════════════════════════════
   WebCraft AI — Auto-Generated Stylesheet
   Site: {schema.get('site_id', 'unknown')}
   Intent: {schema.get('intent', 'unknown')}
   ═══════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family={font_primary.replace(" ", "+")}:wght@300;400;500;600;700&family={font_secondary.replace(" ", "+")}:wght@300;400;600&display=swap');

:root {{
  --color-primary:    {primary};
  --color-secondary:  {secondary};
  --color-bg:         {bg};
  --color-text:       #333333;
  --color-text-light: #666666;
  --color-white:      #ffffff;
  --color-dark:       #0a0a0a;

  --font-primary:     '{font_primary}', sans-serif;
  --font-secondary:   '{font_secondary}', sans-serif;

  --border-radius:    12px;
  --border-radius-sm: 6px;
  --border-radius-lg: 20px;

  --shadow-sm:        0 2px 8px rgba(0,0,0,0.06);
  --shadow-md:        0 4px 20px rgba(0,0,0,0.08);
  --shadow-lg:        0 8px 40px rgba(0,0,0,0.12);

  --transition:       all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  --direction:        {direction};
}}

/* ── Reset & Base ──────────────────────────── */
*, *::before, *::after {{
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}}

html {{
  scroll-behavior: smooth;
  font-size: 16px;
}}

body {{
  font-family: var(--font-primary);
  background-color: var(--color-bg);
  color: var(--color-text);
  direction: {direction};
  line-height: 1.7;
  overflow-x: hidden;
}}

a {{
  text-decoration: none;
  color: inherit;
  transition: var(--transition);
}}

img {{
  max-width: 100%;
  height: auto;
  display: block;
}}

/* ── Navbar ────────────────────────────────── */
.navbar {{
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 5%;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  box-shadow: var(--shadow-sm);
  transition: var(--transition);
}}

.navbar .logo {{
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-primary);
  font-family: var(--font-primary);
}}

.nav-links {{
  display: flex;
  list-style: none;
  gap: 2rem;
}}

.nav-links a {{
  font-weight: 500;
  color: var(--color-text);
  position: relative;
  padding: 0.25rem 0;
}}

.nav-links a:hover {{
  color: var(--color-secondary);
}}

.nav-links a::after {{
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 0;
  height: 2px;
  background: var(--color-secondary);
  transition: var(--transition);
}}

.nav-links a:hover::after {{
  width: 100%;
}}

.menu-toggle {{
  display: none;
  font-size: 1.5rem;
  cursor: pointer;
  background: none;
  border: none;
  color: var(--color-primary);
}}

/* ── Hero ──────────────────────────────────── */
.hero {{
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 6rem 5%;
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-dark) 100%);
  color: var(--color-white);
  position: relative;
  overflow: hidden;
}}

.hero::before {{
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 600px;
  height: 600px;
  border-radius: 50%;
  background: var(--color-secondary);
  opacity: 0.08;
  animation: float 8s ease-in-out infinite;
}}

@keyframes float {{
  0%, 100% {{ transform: translateY(0) rotate(0deg); }}
  50%      {{ transform: translateY(-30px) rotate(10deg); }}
}}

.hero-content h1 {{
  font-size: clamp(2.5rem, 5vw, 4.5rem);
  font-weight: 700;
  margin-bottom: 1.5rem;
  line-height: 1.2;
}}

.hero-content p {{
  font-size: 1.25rem;
  opacity: 0.9;
  max-width: 600px;
  margin: 0 auto 2.5rem;
}}

/* ── Buttons ───────────────────────────────── */
.btn-primary {{
  display: inline-block;
  padding: 0.875rem 2.5rem;
  background: var(--color-secondary);
  color: var(--color-white);
  border-radius: 50px;
  font-weight: 600;
  font-size: 1rem;
  transition: var(--transition);
  border: none;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}}

.btn-primary:hover {{
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(0,0,0,0.3);
}}

/* ── Sections (shared) ─────────────────────── */
section {{
  padding: 5rem 5%;
}}

section h2 {{
  font-size: 2.5rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 3rem;
  color: var(--color-primary);
}}

/* ── Grid Layouts ──────────────────────────── */
.grid-3 {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
}}

.grid-4 {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}}

/* ── Cards ─────────────────────────────────── */
.card {{
  background: var(--color-white);
  border-radius: var(--border-radius);
  padding: 2rem;
  box-shadow: var(--shadow-md);
  transition: var(--transition);
}}

.card:hover {{
  transform: translateY(-5px);
  box-shadow: var(--shadow-lg);
}}

/* ── Forms ─────────────────────────────────── */
.form-group {{
  margin-bottom: 1.5rem;
}}

.form-group label {{
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: var(--color-text);
}}

.form-group input,
.form-group textarea,
.form-group select {{
  width: 100%;
  padding: 0.875rem 1.25rem;
  border: 2px solid #e0e0e0;
  border-radius: var(--border-radius-sm);
  font-family: var(--font-primary);
  font-size: 1rem;
  transition: var(--transition);
}}

.form-group input:focus,
.form-group textarea:focus {{
  outline: none;
  border-color: var(--color-secondary);
  box-shadow: 0 0 0 3px rgba(233, 69, 96, 0.15);
}}

/* ── Footer ────────────────────────────────── */
.footer {{
  background: var(--color-primary);
  color: var(--color-white);
  padding: 3rem 5%;
  text-align: center;
}}

.footer .social-links {{
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  margin: 1.5rem 0;
}}

.footer .social-links a {{
  color: var(--color-white);
  opacity: 0.8;
  transition: var(--transition);
}}

.footer .social-links a:hover {{
  opacity: 1;
  color: var(--color-secondary);
}}

/* ── Responsive ────────────────────────────── */
@media (max-width: 768px) {{
  .menu-toggle {{
    display: block;
  }}
  .nav-links {{
    display: none;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    flex-direction: column;
    background: var(--color-white);
    padding: 1.5rem;
    box-shadow: var(--shadow-md);
    gap: 1rem;
  }}
  .nav-links.open {{
    display: flex;
  }}
  .hero-content h1 {{
    font-size: 2rem;
  }}
  section {{
    padding: 3rem 5%;
  }}
}}
"""
        return tokens

    # ── JS Generation ────────────────────────────────────────────────

    def generate_js(self, schema: dict) -> str:
        """Generate base JavaScript for the site."""
        return """// ═══════════════════════════════════════════
// WebCraft AI — Auto-Generated JavaScript
// ═══════════════════════════════════════════

document.addEventListener('DOMContentLoaded', function() {

  // ── Mobile Menu Toggle ───────────────────
  const menuToggle = document.querySelector('.menu-toggle');
  const navLinks   = document.querySelector('.nav-links');
  if (menuToggle && navLinks) {
    menuToggle.addEventListener('click', () => {
      navLinks.classList.toggle('open');
      menuToggle.textContent = navLinks.classList.contains('open') ? '✕' : '☰';
    });
  }

  // ── Navbar Scroll Effect ──────────────────
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 50) {
        navbar.style.background = 'rgba(255,255,255,0.98)';
        navbar.style.boxShadow  = '0 4px 20px rgba(0,0,0,0.1)';
      } else {
        navbar.style.background = 'rgba(255,255,255,0.95)';
        navbar.style.boxShadow  = '0 2px 8px rgba(0,0,0,0.06)';
      }
    });
  }

  // ── Smooth Scroll for Anchor Links ────────
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        // Close mobile menu after clicking
        if (navLinks) navLinks.classList.remove('open');
      }
    });
  });

  // ── Scroll Reveal Animation ───────────────
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('section').forEach(section => {
    section.style.opacity = '0';
    section.style.transform = 'translateY(30px)';
    section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(section);
  });

  // ── Style for revealed sections ───────────
  const style = document.createElement('style');
  style.textContent = '.revealed { opacity: 1 !important; transform: translateY(0) !important; }';
  document.head.appendChild(style);

  // Don't animate the hero
  const hero = document.querySelector('.hero');
  if (hero) {
    hero.style.opacity = '1';
    hero.style.transform = 'none';
  }
});

// ── Form Handler ──────────────────────────────
async function handleBooking(e) {
  e.preventDefault();
  const form = e.target;
  const data = Object.fromEntries(new FormData(form));
  const btn  = form.querySelector('button[type="submit"]');
  const originalText = btn.textContent;

  btn.textContent = 'Sending...';
  btn.disabled = true;

  // Simulate API call
  await new Promise(resolve => setTimeout(resolve, 1500));

  btn.textContent = '✓ Sent!';
  setTimeout(() => {
    btn.textContent = originalText;
    btn.disabled = false;
    form.reset();
  }, 2000);
}
"""

    # ── AI-Powered Custom Component ──────────────────────────────────

    def generate_custom_component(self, description: str) -> str:
        """Use HF code model to generate a custom HTML component."""
        prompt = f"<!-- HTML component: {description} -->\n<div class=\""
        result = self.hf_inference(
            ModelRegistry.CODE_GENERATION,
            {"inputs": prompt, "parameters": {"max_new_tokens": 300, "temperature": 0.5}}
        )
        if isinstance(result, list) and len(result) > 0:
            return result[0].get("generated_text", "<!-- generation failed -->")
        return "<!-- generation failed -->"
