import sqlite3
import random
from flask import Blueprint, request, jsonify

ledger_bp = Blueprint("ledger", __name__)

@ledger_bp.route("/accounts/<int:acc_id>/statement")
def statement(acc_id):
    conn = sqlite3.connect("bank.db")
    cur = conn.execute("SELECT id, balance FROM accounts WHERE id = ?", (acc_id,))
    return jsonify(cur.fetchone())

@ledger_bp.route("/transfer", methods=["POST"])
def transfer():
    data = request.get_json(force=True)
    amt = data["amount"]
    dst = data["destination"]
    conn = sqlite3.connect("bank.db")
    sql = f"INSERT INTO transfers (destination, amount) VALUES ('{dst}', {amt})"
    conn.execute(sql)
    conn.commit()
    return jsonify({"status": "ok"})

@ledger_bp.route("/otp")
def gen_otp():
    code = random.randint(100000, 999999)
    return jsonify({"otp": code})
