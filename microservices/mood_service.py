"""
Mood Matcher Microservice (Big Pool)
Runs as its own process on port 5004.
Maps a user's mood to matching genres via HTTP JSON requests.
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

MOOD_MAP = {  # mood keyword -> suggested genres and message
    "cozy": {"genres": ["Romance", "Comedy"], "message": "Warm, feel-good picks for a cozy night in"},
    "adventurous": {"genres": ["Fantasy", "Sci-Fi"], "message": "Epic adventures and bold worlds"},
    "thoughtful": {"genres": ["Drama", "Sci-Fi"], "message": "Stories that make you think"},
    "funny": {"genres": ["Comedy"], "message": "Lighthearted laughs"},
    "intense": {"genres": ["Drama", "Sci-Fi"], "message": "Gripping, high-stakes stories"},
}


@app.route("/mood", methods=["POST"])
def match_mood():
    body = request.get_json(force=True)  # parse JSON request: mood keyword
    mood = body.get("mood", "").strip().lower()
    print(f"[MOOD-SVC] POST /mood request: mood={mood!r}")
    data = MOOD_MAP.get(mood, {  # default genres when mood is unknown
        "genres": ["Drama", "Fantasy"],
        "message": "A balanced mix for any mood",
    })
    resp = {"mood": mood or "any", **data}
    print(f"[MOOD-SVC] Response: {resp}")
    return jsonify(resp)


if __name__ == "__main__":
    print("[MOOD-SVC] Starting on http://127.0.0.1:5004")
    app.run(host="127.0.0.1", port=5004, debug=False)  # separate process from Main Program
