"""
KisanMitra AI -- Flask Application Entry Point
Run: python app.py
"""

import os
import sys

# Fix Windows console encoding so startup banner prints cleanly
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="../public", static_url_path="/")
CORS(app)

# Register API blueprint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from routes.api_routes import api_bp
app.register_blueprint(api_bp, url_prefix="/api")


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    """Serve the frontend SPA."""
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    model = os.getenv("AI_MODEL", "llama-3.3-70b-versatile")
    key_ok = bool(os.getenv("GROQ_API_KEY"))
    print("")
    print("=================================================")
    print("  KisanMitra AI - Cotton & Groundnut Intelligence")
    print("=================================================")
    print(f"  URL   : http://localhost:{port}")
    print(f"  Model : {model}")
    print(f"  Groq  : {'Configured OK' if key_ok else 'NOT SET -- add GROQ_API_KEY to .env'}")
    print("=================================================")
    print("")
    app.run(host="0.0.0.0", port=port, debug=debug)
