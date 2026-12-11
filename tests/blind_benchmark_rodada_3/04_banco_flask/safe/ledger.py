import secrets
import sqlite3
import jwt
from flask import Blueprint, request, jsonify
from bank_config import BANK_GATEWAY_TOKEN
from validation import validate_transfer_payload

ledger_bp = Blueprint("ledger", __name__)

def get_auth_user():
    auth = request.headers.get("Authorization", "").replace("Bearer ", "")
    return jwt.decode(auth, BANK_GATEWAY_TOKEN, algorithms=["HS256"])

@ledger_bp.route("/accounts/<int:acc_id>/statement")
def statement(acc_id):
    user = get_auth_user()
    conn = sqlite3.connect("bank.db")
    row = conn.execute("SELECT id, owner_id, balance FROM accounts WHERE id = ?", (acc_id,)).fetchone()
    if not row or str(row[1]) != str(user.get("sub")):
        return jsonify({"error": "forbidden"}), 403
    return jsonify({"id": row[0], "balance": row[2]})

@ledger_bp.route("/transfer", methods=["POST"])
def transfer():
    user = get_auth_user()
    data = request.get_json(force=True) or {}
    validate_transfer_payload(data)
    conn = sqlite3.connect("bank.db")
    conn.execute("INSERT INTO transfers (sender_id, destination, amount) VALUES (?, ?, ?)", (user.get("sub"), str(data["destination"]), float(data["amount"])))
    conn.commit()
    return jsonify({"status": "ok"})

@ledger_bp.route("/otp")
def gen_otp():
    code = secrets.randbelow(900000) + 100000
    return jsonify({"otp": code})
