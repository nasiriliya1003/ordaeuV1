"""
ORDAEU Web Server — thin Flask wrapper around the orchestrator.
Serves the chat UI and exposes a single /chat POST endpoint.

Usage:
    pip install flask
    python server.py
Then open http://localhost:5000 in your browser.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder="ui", static_url_path="")
CORS(app)

# Lazy-load orchestrator so import errors don't prevent startup
_orchestrator = None

def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        from src.orchestrator.loop import ORDAEUOrchestrator
        _orchestrator = ORDAEUOrchestrator()
    return _orchestrator


@app.route("/")
def index():
    return send_from_directory("ui", "chat.html")


@app.route("/chat", methods=["POST"])
def chat():
    data       = request.get_json(force=True)
    user_input = (data.get("message") or "").strip()
    if not user_input:
        return jsonify({"error": "Empty message"}), 400
    try:
        orc      = get_orchestrator()
        response = orc.run(user_input)
        return jsonify({
            "response": response,
            "user_id":  orc.user_id,
            "session":  orc.session_id,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/status")
def status():
    try:
        orc = get_orchestrator()
        return jsonify({
            "user_id":    orc.user_id,
            "session_id": orc.session_id,
            "rag_ready":  orc.retriever is not None,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  ORDAEU Web Interface")
    print("  Open: http://localhost:5000")
    print("="*55 + "\n")
    app.run(debug=False, port=5000)
