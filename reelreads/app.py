from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import urllib.error
# services_client talks to microservices over HTTP — never imports their code
from services_client import (
    auth_login, auth_register, auth_verify,
    fetch_quote, fetch_recommendations, fetch_mood_genres,
)

app = Flask(__name__)
app.secret_key = "reelreads-secret-key-cs361"

ITEMS = [
    {"id": 1,  "type": "book",  "title": "The Hitchhiker's Guide to the Galaxy", "author": "Douglas Adams",       "genre": "Sci-Fi",    "rating": 4.8, "description": "A comedic sci-fi adventure about the end of Earth and what comes after.", "time_to_finish": "~5 hours"},
    {"id": 2,  "type": "book",  "title": "To Kill a Mockingbird",                "author": "Harper Lee",          "genre": "Drama",     "rating": 4.9, "description": "A powerful story of racial injustice and childhood innocence in the American South.", "time_to_finish": "~7 hours"},
    {"id": 3,  "type": "book",  "title": "Dune",                                 "author": "Frank Herbert",       "genre": "Sci-Fi",    "rating": 4.7, "description": "An epic tale of politics, religion, and ecology on a desert planet.", "time_to_finish": "~21 hours"},
    {"id": 4,  "type": "book",  "title": "Pride and Prejudice",                  "author": "Jane Austen",         "genre": "Romance",   "rating": 4.6, "description": "A witty exploration of manners, marriage, and love in 19th-century England.", "time_to_finish": "~10 hours"},
    {"id": 5,  "type": "book",  "title": "The Name of the Wind",                 "author": "Patrick Rothfuss",    "genre": "Fantasy",   "rating": 4.8, "description": "A legendary hero recounts his extraordinary life in this epic fantasy.", "time_to_finish": "~18 hours"},
    {"id": 6,  "type": "movie", "title": "Inception",                            "author": "Christopher Nolan",   "genre": "Sci-Fi",    "rating": 4.8, "description": "A thief who steals corporate secrets through dream-sharing technology.", "time_to_finish": "~2.5 hours"},
    {"id": 7,  "type": "movie", "title": "The Grand Budapest Hotel",             "author": "Wes Anderson",        "genre": "Comedy",    "rating": 4.6, "description": "A whimsical adventure of a legendary hotel concierge and his lobby boy.", "time_to_finish": "~1.7 hours"},
    {"id": 8,  "type": "movie", "title": "Parasite",                             "author": "Bong Joon-ho",        "genre": "Drama",     "rating": 4.9, "description": "A dark, Oscar-winning thriller about class inequality in South Korea.", "time_to_finish": "~2.2 hours"},
    {"id": 9,  "type": "movie", "title": "Spirited Away",                        "author": "Hayao Miyazaki",      "genre": "Fantasy",   "rating": 4.9, "description": "A young girl wanders into a world of spirits and must work to free her parents.", "time_to_finish": "~2 hours"},
    {"id": 10, "type": "movie", "title": "Everything Everywhere All at Once",    "author": "The Daniels",         "genre": "Sci-Fi",    "rating": 4.8, "description": "A middle-aged laundromat owner discovers she must connect with parallel universe versions of herself.", "time_to_finish": "~2.5 hours"},
]

GENRES = sorted(set(i["genre"] for i in ITEMS))


def get_favorites():
    return session.get("favorites", [])


def get_item_by_id(item_id):
    return next((i for i in ITEMS if i["id"] == item_id), None)


def get_logged_in_user():
    token = session.get("auth_token")
    if not token:
        return None
    try:
        result = auth_verify(token)  # HTTP request to User Auth microservice
        return result.get("username") if result.get("valid") else None
    except (urllib.error.URLError, TimeoutError):
        return None


def favorite_genres():
    fav_ids = get_favorites()
    genres = []
    for i in fav_ids:
        item = get_item_by_id(i)
        if item:
            genres.append(item["genre"])
    return list(dict.fromkeys(genres))  # unique genres from saved favorites


@app.context_processor
def inject_user():
    return {"user": get_logged_in_user()}


@app.route("/")
def index():
    favorites = get_favorites()
    recommendations = []
    try:
        genres = favorite_genres() or ["Sci-Fi", "Fantasy"]
        data = fetch_recommendations(genres, count=3)  # HTTP request to Recommendation microservice
        recommendations = data.get("recommendations", [])
    except (urllib.error.URLError, TimeoutError):
        pass  # service offline — page still loads without recommendations
    return render_template("index.html", items=ITEMS, genres=GENRES,
                           favorites=favorites, recommendations=recommendations)


@app.route("/search")
def search():
    query = request.args.get("q", "").strip().lower()
    genre = request.args.get("genre", "").strip()
    kind = request.args.get("type", "").strip()
    mood = request.args.get("mood", "").strip()
    mood_info = None

    if mood:
        try:
            mood_info = fetch_mood_genres(mood)  # HTTP request to Mood Matcher microservice
            if not genre and mood_info.get("genres"):
                genre = mood_info["genres"][0]  # auto-apply first suggested genre
        except (urllib.error.URLError, TimeoutError):
            pass

    results = ITEMS
    if query:
        results = [i for i in results if query in i["title"].lower() or query in i["author"].lower()]
    if genre:
        results = [i for i in results if i["genre"] == genre]
    if kind:
        results = [i for i in results if i["type"] == kind]

    favorites = get_favorites()
    return render_template("search.html", results=results, genres=GENRES,
                           query=query, genre=genre, kind=kind,
                           mood=mood, mood_info=mood_info, favorites=favorites)


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    item = get_item_by_id(item_id)
    if not item:
        return redirect(url_for("index"))
    favorites = get_favorites()
    quote_data = None
    try:
        quote_data = fetch_quote(item["title"], item["type"])  # HTTP request to Quote microservice
    except (urllib.error.URLError, TimeoutError):
        pass  # service offline — detail page still loads without quote
    return render_template("detail.html", item=item, favorites=favorites, quote=quote_data)


@app.route("/favorites")
def favorites():
    fav_ids = get_favorites()
    fav_items = [get_item_by_id(i) for i in fav_ids if get_item_by_id(i)]
    return render_template("favorites.html", favorites=fav_items)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            data = auth_login(username, password)  # HTTP request to User Auth microservice
            session["auth_token"] = data["token"]  # store token returned in JSON response
            session["username"] = data["username"]
            return redirect(url_for("index"))
        except urllib.error.HTTPError:
            flash("Invalid username or password.", "error")
        except (urllib.error.URLError, TimeoutError):
            flash("Auth service unavailable. Start user_auth_service.py first.", "error")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            data = auth_register(username, password)  # HTTP request to User Auth microservice
            session["auth_token"] = data["token"]
            session["username"] = data["username"]
            return redirect(url_for("index"))
        except urllib.error.HTTPError as e:
            err = e.read().decode() if e.fp else ""
            flash("Registration failed. Username may already exist.", "error")
        except (urllib.error.URLError, TimeoutError):
            flash("Auth service unavailable. Start user_auth_service.py first.", "error")
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("auth_token", None)
    session.pop("username", None)
    return redirect(url_for("index"))


@app.route("/favorite/toggle/<int:item_id>", methods=["POST"])
def toggle_favorite(item_id):
    favs = get_favorites()
    if item_id in favs:
        favs.remove(item_id)
        action = "removed"
    else:
        favs.append(item_id)
        action = "added"
    session["favorites"] = favs
    return jsonify({"action": action, "count": len(favs)})


@app.route("/favorite/remove/<int:item_id>", methods=["POST"])
def remove_favorite(item_id):
    favs = get_favorites()
    if item_id in favs:
        favs.remove(item_id)
    session["favorites"] = favs
    return redirect(url_for("favorites"))


@app.route("/clear_favorites", methods=["POST"])
def clear_favorites():
    session["favorites"] = []
    return redirect(url_for("favorites"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)  # Main Program — separate process from all microservices
