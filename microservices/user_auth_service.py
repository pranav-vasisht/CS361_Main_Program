"""
User Auth Microservice (Small Pool)
Runs as its own process on port 5001.
Handles login, registration, and token verification via HTTP JSON requests.
"""
from flask import Flask, request, jsonify
import json
import os
import secrets

app = Flask(__name__)
USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")  # persisted credentials
TOKENS = {}  # in-memory token store: token -> username


def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"demo": "demo123"}  # default demo account for testing


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


@app.route("/login", methods=["POST"])
def login():
    body = request.get_json(force=True)  # parse JSON request body from Main Program
    username = body.get("username", "").strip()
    password = body.get("password", "")
    users = load_users()
    print(f"[USER-AUTH] POST /login request: username={username!r}")
    if username not in users or users[username] != password:
        print("[USER-AUTH] Response: 401 invalid credentials")
        return jsonify({"error": "Invalid username or password"}), 401
    token = secrets.token_hex(16)  # issue session token on success
    TOKENS[token] = username
    resp = {"token": token, "username": username, "message": "Login successful"}
    print(f"[USER-AUTH] Response: {resp}")
    return jsonify(resp)


@app.route("/register", methods=["POST"])
def register():
    body = request.get_json(force=True)  # parse JSON request body from Main Program
    username = body.get("username", "").strip()
    password = body.get("password", "")
    users = load_users()
    print(f"[USER-AUTH] POST /register request: username={username!r}")
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    if username in users:
        return jsonify({"error": "Username already exists"}), 409
    users[username] = password
    save_users(users)
    token = secrets.token_hex(16)
    TOKENS[token] = username
    resp = {"token": token, "username": username, "message": "Account created"}
    print(f"[USER-AUTH] Response: {resp}")
    return jsonify(resp)


@app.route("/verify", methods=["POST"])
def verify():
    body = request.get_json(force=True)  # Main Program sends stored session token
    token = body.get("token", "")
    print(f"[USER-AUTH] POST /verify request: token={token[:8]}...")
    username = TOKENS.get(token)  # look up token issued at login/register
    if not username:
        print("[USER-AUTH] Response: valid=False")
        return jsonify({"valid": False})
    resp = {"valid": True, "username": username}
    print(f"[USER-AUTH] Response: {resp}")
    return jsonify(resp)


if __name__ == "__main__":
    print("[USER-AUTH] Starting on http://127.0.0.1:5001")
    app.run(host="127.0.0.1", port=5001, debug=False)  # separate process from Main Program
