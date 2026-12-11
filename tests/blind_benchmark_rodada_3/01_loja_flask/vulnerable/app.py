import logging
from flask import Flask, request, jsonify
from config import StoreConfig
from orders import orders_bp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("store")

app = Flask(__name__)
app.config["SECRET_KEY"] = StoreConfig.JWT_SECRET
app.config["SESSION_COOKIE_SECURE"] = StoreConfig.SESSION_COOKIE_SECURE
app.config["SESSION_COOKIE_HTTPONLY"] = StoreConfig.SESSION_COOKIE_HTTPONLY
app.register_blueprint(orders_bp)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/login", methods=["POST"])
def login():
    payload = request.get_json() or {}
    user = payload.get("username", "")
    pwd = payload.get("password", "")
    logger.info(f"Login attempt for {user} with password {pwd}")
    return jsonify({"authenticated": True})

@app.errorhandler(Exception)
def handle_error(err):
    return jsonify({"error": str(err)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=StoreConfig.DEBUG)
