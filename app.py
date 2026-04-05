"""
WebCraft AI — Flask Application Entry Point
=============================================
Creates the Flask app, registers blueprints, and initialises middleware.
"""

from flask import Flask
from flask_cors import CORS

from webcraft_ai.config import Config


def create_app(config_class=Config):
    """Application factory pattern."""

    app = Flask(__name__)
    app.config.from_object(config_class)

    # ── CORS ────────────────────────────────────────────────────────
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ── Register Blueprints ─────────────────────────────────────────
    from webcraft_ai.routes.health import health_bp
    from webcraft_ai.routes.generate import generate_bp
    from webcraft_ai.routes.export import export_bp

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(generate_bp, url_prefix="/api/generate")
    app.register_blueprint(export_bp, url_prefix="/api/export")

    # ── Ensure directories exist ────────────────────────────────────
    import os
    os.makedirs(Config.GENERATED_ASSETS_DIR, exist_ok=True)

    # ── Frontend Web UI ─────────────────────────────────────────────
    from flask import render_template
    @app.route("/")
    def index():
        return render_template("frontend.html")

    return app
