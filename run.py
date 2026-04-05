"""
WebCraft AI — Run Server
==========================
Entry point to start the Flask development server.
Usage: python run.py
"""

from webcraft_ai.app import create_app

app = create_app()

if __name__ == "__main__":
    print("=" * 55)
    print("  🚀 WebCraft AI — Conversational Web Builder")
    print("  📡 Server: http://localhost:5000")
    print("  📋 Health: http://localhost:5000/api/health")
    print("  🔧 Mode:   Development")
    print("=" * 55)

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000,
    )
