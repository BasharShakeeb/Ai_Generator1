"""
WebCraft AI — Health Route
============================
Simple health check endpoint for monitoring and load balancers.
"""

from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    """GET /api/health — Returns server status."""
    return jsonify({
        "status": "ok",
        "service": "WebCraft AI",
        "version": "1.0.0",
        "agents": [
            "nlp_agent",
            "schema_agent",
            "code_agent",
            "content_agent",
            "image_agent",
            "design_agent",
            "export_agent",
        ],
    }), 200
