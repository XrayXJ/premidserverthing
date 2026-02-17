"""
PreMiD Relay Server
-------------------
Host this on Railway/Render/any free Python host.
PreMiD forwards activity data here via POST.
Your WispByte bot fetches from here via GET.

Setup:
1. Deploy this to Railway or Render (free tier)
2. Set PreMiD Forwarding URL to: https://your-app.railway.app/activity
3. Set PREMID_API_URL env var in WispByte to: https://your-app.railway.app/activity
"""

from flask import Flask, request, jsonify
import time

app = Flask(__name__)

# Store latest activity in memory
latest_activity = {}
last_updated = 0

# Optional: Set a secret key to prevent random people from POSTing fake data
# Set this as an env var: RELAY_SECRET=yoursecretkey
import os
RELAY_SECRET = os.environ.get("RELAY_SECRET", None)

@app.route("/", methods=["GET"])
def home():
    return "PreMiD Relay Server is running! ✅"

@app.route("/activity", methods=["GET"])
def get_activity():
    """Bot fetches from here."""
    if not latest_activity:
        return jsonify({"error": "No activity data yet"}), 404
    return jsonify({
        **latest_activity,
        "last_updated": last_updated,
        "age_seconds": int(time.time() - last_updated)
    })

@app.route("/activity", methods=["POST"])
def post_activity():
    """PreMiD posts here."""
    global latest_activity, last_updated

    # Optional secret check
    if RELAY_SECRET:
        if request.headers.get("X-Relay-Secret") != RELAY_SECRET:
            return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No JSON data"}), 400

    latest_activity = data
    last_updated = time.time()
    print(f"✅ Activity updated: {data.get('details', 'unknown')}")
    return jsonify({"ok": True})

@app.route("/clear", methods=["POST"])
def clear_activity():
    """Clear stored activity (e.g. when you stop playing)."""
    global latest_activity, last_updated
    latest_activity = {}
    last_updated = 0
    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
