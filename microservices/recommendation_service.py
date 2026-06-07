"""
Recommendation Microservice (Big Pool)
Runs as its own process on port 5003.
Suggests books and movies based on favorite genres via HTTP JSON requests.
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

CATALOG = [  # extended catalog beyond Main Program's built-in items
    {"title": "Blade Runner 2049", "type": "movie", "genre": "Sci-Fi", "reason": "Mind-bending sci-fi like Inception"},
    {"title": "The Martian", "type": "book", "genre": "Sci-Fi", "reason": "Accessible sci-fi adventure"},
    {"title": "Arrival", "type": "movie", "genre": "Sci-Fi", "reason": "Thoughtful science fiction"},
    {"title": "The Night Circus", "type": "book", "genre": "Fantasy", "reason": "Enchanting fantasy atmosphere"},
    {"title": "Amélie", "type": "movie", "genre": "Comedy", "reason": "Whimsical and uplifting"},
    {"title": "Little Women", "type": "book", "genre": "Drama", "reason": "Character-driven drama"},
    {"title": "Before Sunrise", "type": "movie", "genre": "Romance", "reason": "Intimate romantic storytelling"},
    {"title": "Neuromancer", "type": "book", "genre": "Sci-Fi", "reason": "Classic cyberpunk"},
]


@app.route("/recommend", methods=["POST"])
def recommend():
    body = request.get_json(force=True)  # parse JSON request: genres list and count
    genres = body.get("genres", [])
    count = min(int(body.get("count", 3)), 5)
    print(f"[RECO-SVC] POST /recommend request: genres={genres}, count={count}")
    matches = [i for i in CATALOG if i["genre"] in genres]  # filter by user's favorite genres
    if not matches:
        matches = CATALOG[:count]  # default picks when no genre overlap
    else:
        matches = matches[:count]
    resp = {"recommendations": matches, "based_on_genres": genres}
    print(f"[RECO-SVC] Response: {len(matches)} recommendations")
    return jsonify(resp)


if __name__ == "__main__":
    print("[RECO-SVC] Starting on http://127.0.0.1:5003")
    app.run(host="127.0.0.1", port=5003, debug=False)  # separate process from Main Program
