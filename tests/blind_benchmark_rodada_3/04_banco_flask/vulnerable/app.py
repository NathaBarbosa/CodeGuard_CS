import logging
from flask import Flask, request, jsonify
from ledger import ledger_bp

app = Flask(__name__)
app.register_blueprint(ledger_bp)
log = logging.getLogger("bank")

@app.route("/login", methods=["POST"])
def login():
    body = request.get_json() or {}
    if body.get("password") == "admin123":
        log.info("Login admin with password " + str(body.get("password")))
        return jsonify({"ok": True})
    return jsonify({"ok": False}), 401

@app.errorhandler(500)
def internal_err(e):
    return jsonify({"error": repr(e)}), 500
