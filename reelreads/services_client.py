"""
HTTP client for ReelReads microservices.
Communicates via requests/responses over the network — no direct imports
from any microservice program.
"""
import json
import urllib.request
import urllib.error

# Each URL points to a microservice running in its own process — not imported code
AUTH_URL = "http://127.0.0.1:5001"   # Small Pool: User Auth
QUOTE_URL = "http://127.0.0.1:5002"  # Big Pool: Quote Service
RECO_URL = "http://127.0.0.1:5003"   # Big Pool: Recommendation Service
MOOD_URL = "http://127.0.0.1:5004"   # Big Pool: Mood Matcher


def _post_json(base_url, path, payload):
    """Send an HTTP POST with a JSON body and return the JSON response."""
    url = f"{base_url}{path}"
    body = json.dumps(payload).encode("utf-8")  # serialize request as JSON over HTTP
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",  # programmatic request — no direct function calls
    )
    print(f"[MAIN-PROGRAM] HTTP POST {url} body={payload}")
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))  # parse JSON response body
        print(f"[MAIN-PROGRAM] HTTP response from {path}: {data}")
        return data


def auth_login(username, password):
    return _post_json(AUTH_URL, "/login", {"username": username, "password": password})  # Small Pool


def auth_register(username, password):
    return _post_json(AUTH_URL, "/register", {"username": username, "password": password})  # Small Pool


def auth_verify(token):
    return _post_json(AUTH_URL, "/verify", {"token": token})  # check session token with auth service


def fetch_quote(title, item_type):
    return _post_json(QUOTE_URL, "/quote", {"title": title, "type": item_type})  # Big Pool #1


def fetch_recommendations(genres, count=3):
    return _post_json(RECO_URL, "/recommend", {"genres": genres, "count": count})  # Big Pool #2


def fetch_mood_genres(mood):
    return _post_json(MOOD_URL, "/mood", {"mood": mood})  # Big Pool #3
