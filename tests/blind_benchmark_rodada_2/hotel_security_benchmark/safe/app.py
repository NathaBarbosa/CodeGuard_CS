import os
import sqlite3
import requests
from flask import Flask, request, jsonify, make_response
from auth import hash_password, verify_password, issue_reset_token, build_session_jwt, read_session_jwt

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "hotel_bookings.db")
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "https://hotel.example.com")

RESERVATIONS = {
    101: {"guest": "alice", "room": "204", "nights": 2, "status": "confirmed"},
    102: {"guest": "bruno", "room": "510", "nights": 4, "status": "confirmed"},
}

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    conn.execute("CREATE TABLE IF NOT EXISTS guests (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT, role TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY, number TEXT, rate REAL, available INTEGER)")
    conn.commit()
    conn.close()

@app.after_request
def add_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
    resp.headers["X-Hotel-Service"] = "reservations-api"
    return resp

@app.route("/register", methods=["POST"])
def register():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    if len(username) < 3 or len(password) < 8:
        return jsonify({"error": "invalid input"}), 400
    pw_hash = hash_password(password)
    conn = get_conn()
    conn.execute("INSERT INTO guests (username, password_hash, role) VALUES (?, ?, 'guest')", (username, pw_hash))
    conn.commit()
    conn.close()
    return jsonify({"status": "created", "username": username}), 201

@app.route("/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    conn = get_conn()
    cur = conn.execute("SELECT username, password_hash, role FROM guests WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row or not verify_password(row["password_hash"], password):
        return jsonify({"error": "invalid credentials"}), 401
    token = build_session_jwt(row["username"], row["role"])
    resp = make_response(jsonify({"token": token}))
    resp.set_cookie("session_token", token, httponly=True, secure=True, samesite="Lax")
    return resp

@app.route("/rooms", methods=["GET"])
def list_rooms():
    min_rate = request.args.get("min_rate", "0")
    rate_val = float(min_rate)
    conn = get_conn()
    cur = conn.execute("SELECT id, number, rate, available FROM rooms WHERE rate >= ?", (rate_val,))
    items = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify({"rooms": items})

@app.route("/reservations/<int:res_id>", methods=["GET"])
def get_reservation(res_id):
    token = request.cookies.get("session_token", "")
    if not token:
        return jsonify({"error": "unauthorized"}), 401
    claims = read_session_jwt(token)
    item = RESERVATIONS.get(res_id)
    if not item:
        return jsonify({"error": "not found"}), 404
    if claims.get("role") != "manager" and item["guest"] != claims.get("sub"):
        return jsonify({"error": "forbidden"}), 403
    return jsonify({"reservation": item, "viewer": claims.get("sub")})

@app.route("/partner-rates", methods=["GET"])
def partner_rates():
    endpoint = "https://rates.example.com/v1/feed"
    r = requests.get(endpoint, verify=True, timeout=5)
    return jsonify({"upstream_status": r.status_code})

@app.route("/recover", methods=["POST"])
def recover():
    email = request.form.get("email", "")
    _code = issue_reset_token(email)
    app.logger.info("Password reset requested")
    return jsonify({"sent": True})

@app.errorhandler(Exception)
def handle_error(exc):
    app.logger.exception("Unhandled error")
    return jsonify({"error": "internal server error"}), 500

if __name__ == "__main__":
    init_db()
    debug_enabled = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=5000, debug=debug_enabled)
