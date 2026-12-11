import logging
from flask import Flask, request, jsonify
from werkzeug.security import check_password_hash
from auth import ADMIN_HASH
from ledger import ledger_bp

app = Flask(__name__)
app.register_blueprint(ledger_bp)
log = logging.getLogger("bank")

@app.route("/login", methods=["POST"])
def login():
    body = request.get_json() or {}
    pwd = str(body.get("password", ""))
    if check_password_hash(ADMIN_HASH, pwd):
        log.info("Admin login succeeded for user=%s", body.get("username"))
        return jsonify({"ok": True})
    return jsonify({"ok": False}), 401

@app.errorhandler(500)
def internal_err(e):
    log.exception("Internal bank error")
    return jsonify({"error": "internal error"}), 500
