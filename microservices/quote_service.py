"""
Quote Microservice (Big Pool)
Runs as its own process on port 5002.
Returns memorable quotes for books and movies via HTTP JSON requests.
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

QUOTES = {  # lookup table keyed by lowercase title
    "the hitchhiker's guide to the galaxy": {
        "quote": "Don't panic.",
        "source": "The Hitchhiker's Guide to the Galaxy",
    },
    "dune": {
        "quote": "Fear is the mind-killer.",
        "source": "Dune",
    },
    "inception": {
        "quote": "You mustn't be afraid to dream a little bigger, darling.",
        "source": "Inception",
    },
    "parasite": {
        "quote": "You know what kind of plan never fails? No plan at all.",
        "source": "Parasite",
    },
    "spirited away": {
        "quote": "Once you've met someone, you never really forget them.",
        "source": "Spirited Away",
    },
    "default": {
        "quote": "A reader lives a thousand lives before he dies.",
        "source": "George R.R. Martin",
    },
}


@app.route("/quote", methods=["POST"])
def get_quote():
    body = request.get_json(force=True)  # parse JSON request: title and type
    title = body.get("title", "").strip().lower()
    item_type = body.get("type", "book")
    print(f"[QUOTE-SVC] POST /quote request: title={title!r}, type={item_type!r}")
    data = QUOTES.get(title, QUOTES["default"])  # fallback quote if title not found
    resp = {"title": body.get("title", ""), "type": item_type, **data}
    print(f"[QUOTE-SVC] Response: {resp}")
    return jsonify(resp)


if __name__ == "__main__":
    print("[QUOTE-SVC] Starting on http://127.0.0.1:5002")
    app.run(host="127.0.0.1", port=5002, debug=False)  # separate process from Main Program
