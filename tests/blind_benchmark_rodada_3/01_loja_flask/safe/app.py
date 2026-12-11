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
    logger.info("Login attempt for user=%s", user)
    return jsonify({"authenticated": True})

@app.errorhandler(Exception)
def handle_error(err):
    logger.exception("Unhandled application error")
    return jsonify({"error": "internal server error"}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=StoreConfig.DEBUG)
