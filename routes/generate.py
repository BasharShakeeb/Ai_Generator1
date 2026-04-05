"""
WebCraft AI — Generate Routes
================================
All generation endpoints:
  POST /api/generate/analyze   → NLP analysis only
  POST /api/generate/design    → Design palette selection
  POST /api/generate/schema    → Schema from prompt/intent
  POST /api/generate/content   → Section content generation
  POST /api/generate/code      → HTML/CSS/JS from schema
  POST /api/generate/image     → Hero/section image generation
  POST /api/generate/full      → Full pipeline (prompt → site)
  POST /api/generate/refine    → Refine existing site
"""

import time
from flask import Blueprint, request, jsonify

from webcraft_ai.agents.orchestrator import Orchestrator

generate_bp = Blueprint("generate", __name__)

# ── Lazy-initialise the orchestrator ─────────────────────────────────
# Created on first request to avoid slow startup
_orchestrator = None


def _get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator


# ═══════════════════════════════════════════════════════════════════
# Route 1: Analyze Prompt (NLP Agent only)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/analyze", methods=["POST"])
def analyze_prompt():
    """
    POST /api/generate/analyze
    Body: {"prompt": "أريد موقع لمطعم سوشي في الرياض"}
    Returns: intent, confidence, entities, translations
    """
    data = request.get_json(silent=True)
    if not data or "prompt" not in data:
        return jsonify({"error": "prompt is required"}), 400

    start = time.time()
    orch = _get_orchestrator()
    result = orch.analyze_prompt(data["prompt"])

    return jsonify({
        "status": "success",
        "processing_time_ms": round((time.time() - start) * 1000),
        "data": result,
    }), 200


# ═══════════════════════════════════════════════════════════════════
# Route 2: Design Selection (Design Agent)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/design", methods=["POST"])
def select_design():
    """
    POST /api/generate/design
    Body: {"intent": "restaurant_website", "lang": "ar", "mood": "elegant"}
    Returns: palette, fonts, layout preferences
    """
    data = request.get_json(silent=True)
    if not data or "intent" not in data:
        return jsonify({"error": "intent is required"}), 400

    orch = _get_orchestrator()
    result = orch.get_design(
        data["intent"],
        lang=data.get("lang", "en"),
        mood=data.get("mood"),
    )

    return jsonify({"status": "success", "design": result}), 200


# ═══════════════════════════════════════════════════════════════════
# Route 3: Generate Schema
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/schema", methods=["POST"])
def generate_schema():
    """
    POST /api/generate/schema
    Body: {"prompt": "..."} or {"intent_object": {...}}
    Returns: complete site schema (JSON)
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body required"}), 400

    orch = _get_orchestrator()

    if "prompt" in data:
        intent_obj = orch.analyze_prompt(data["prompt"])
    elif "intent_object" in data:
        intent_obj = data["intent_object"]
    else:
        return jsonify({"error": "prompt or intent_object required"}), 400

    schema = orch.build_schema(intent_obj)

    return jsonify({
        "status": "success",
        "site_id": schema["site_id"],
        "schema": schema,
    }), 200


# ═══════════════════════════════════════════════════════════════════
# Route 4: Generate Content (Content Agent)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/content", methods=["POST"])
def generate_content():
    """
    POST /api/generate/content
    Body: {"section_type": "hero", "context": {"type": "restaurant", "name": "Sushi House"}}
    Returns: generated content for the section
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body required"}), 400

    section_type = data.get("section_type", "hero")
    context = data.get("context", {})

    orch = _get_orchestrator()
    content = orch.generate_content(section_type, context)

    return jsonify({"status": "success", "content": content}), 200


# ═══════════════════════════════════════════════════════════════════
# Route 5: Generate Code from Schema (Code Agent)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/code", methods=["POST"])
def generate_code():
    """
    POST /api/generate/code
    Body: {"schema": {...}}
    Returns: {html, css, js}
    """
    data = request.get_json(silent=True)
    schema = data.get("schema") if data else None
    if not schema:
        return jsonify({"error": "schema is required"}), 400

    orch = _get_orchestrator()
    code = orch.generate_code(schema)

    return jsonify({
        "status": "success",
        "files": {
            "index.html": code["html"],
            "style.css": code["css"],
            "app.js": code["js"],
        },
        "preview_url": f"/preview/{schema.get('site_id', 'unknown')}",
    }), 200


# ═══════════════════════════════════════════════════════════════════
# Route 6: Generate Image (Image Agent)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/image", methods=["POST"])
def generate_image():
    """
    POST /api/generate/image
    Body: {"description": "sushi restaurant hero", "style": "hero"}
    Returns: image URL and path
    """
    data = request.get_json(silent=True)
    if not data or "description" not in data:
        return jsonify({"error": "description is required"}), 400

    orch = _get_orchestrator()
    result = orch.generate_image(
        data["description"],
        style=data.get("style", "hero")
    )

    return jsonify({"status": "success", "image": result}), 200


# ═══════════════════════════════════════════════════════════════════
# Route 7: Full Pipeline (All Agents)
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/full", methods=["POST"])
def full_pipeline():
    """
    POST /api/generate/full
    Body: {"prompt": "...", "generate_images": false}
    Returns: intent + schema + code + export_url
    """
    data = request.get_json(silent=True)
    prompt = data.get("prompt") if data else None
    if not prompt:
        return jsonify({"error": "prompt is required"}), 400

    generate_images = data.get("generate_images", False)

    orch = _get_orchestrator()
    result = orch.run_full_pipeline(prompt, generate_images=generate_images)

    return jsonify(result), 200


# ═══════════════════════════════════════════════════════════════════
# Route 8: Refine Existing Site
# ═══════════════════════════════════════════════════════════════════

@generate_bp.route("/refine", methods=["POST"])
def refine_site():
    """
    POST /api/generate/refine
    Body: {"site_id": "xxx", "schema": {...}, "change_prompt": "make colors darker"}
    Returns: updated schema + regenerated code
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body required"}), 400

    site_id = data.get("site_id")
    schema = data.get("schema")
    change_prompt = data.get("change_prompt")

    if not all([site_id, schema, change_prompt]):
        return jsonify({"error": "site_id, schema, and change_prompt are all required"}), 400

    orch = _get_orchestrator()
    result = orch.refine_site(schema, change_prompt)

    return jsonify(result), 200
