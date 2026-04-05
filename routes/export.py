"""
WebCraft AI — Export Routes
==============================
  GET  /api/export/<site_id>         → Download ZIP
  POST /api/export/base64            → Get base64 bundle
  POST /api/export/files             → Get raw file contents
"""

import io
from flask import Blueprint, request, jsonify, send_file

from webcraft_ai.agents.orchestrator import Orchestrator

export_bp = Blueprint("export", __name__)

_orchestrator = None


def _get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator


# ═══════════════════════════════════════════════════════════════════
# Route 1: Download ZIP
# ═══════════════════════════════════════════════════════════════════

@export_bp.route("/download", methods=["POST"])
def download_zip():
    """
    POST /api/export/download
    Body: {"code": {"html": "...", "css": "...", "js": "..."}}
    Returns: ZIP file download
    """
    data = request.get_json(silent=True)
    if not data or "code" not in data:
        return jsonify({"error": "code object is required"}), 400

    orch = _get_orchestrator()
    result = orch.export_site(data["code"], format="zip")

    buffer = io.BytesIO(result["data"])
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name="webcraft-site.zip",
    )


# ═══════════════════════════════════════════════════════════════════
# Route 2: Base64 Export
# ═══════════════════════════════════════════════════════════════════

@export_bp.route("/base64", methods=["POST"])
def export_base64():
    """
    POST /api/export/base64
    Body: {"code": {"html": "...", "css": "...", "js": "..."}}
    Returns: base64-encoded file contents
    """
    data = request.get_json(silent=True)
    if not data or "code" not in data:
        return jsonify({"error": "code object is required"}), 400

    orch = _get_orchestrator()
    result = orch.export_site(data["code"], format="base64")

    return jsonify({"status": "success", **result}), 200


# ═══════════════════════════════════════════════════════════════════
# Route 3: Raw Files Export
# ═══════════════════════════════════════════════════════════════════

@export_bp.route("/files", methods=["POST"])
def export_files():
    """
    POST /api/export/files
    Body: {"code": {"html": "...", "css": "...", "js": "..."}}
    Returns: raw file contents as JSON
    """
    data = request.get_json(silent=True)
    if not data or "code" not in data:
        return jsonify({"error": "code object is required"}), 400

    orch = _get_orchestrator()
    result = orch.export_site(data["code"], format="files")

    return jsonify({"status": "success", **result}), 200
