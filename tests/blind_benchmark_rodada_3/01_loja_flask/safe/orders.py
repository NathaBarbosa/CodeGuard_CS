import sqlite3
import requests
from flask import Blueprint, request, jsonify, render_template_string
from auth_service import decode_session_jwt
from schemas import validate_search_term

orders_bp = Blueprint("orders", __name__)

def get_db():
    return sqlite3.connect("store.db")

@orders_bp.route("/search")
def search_products():
    term = validate_search_term(request.args.get("q", ""))
    conn = get_db()
    rows = conn.execute("SELECT id, name, price FROM products WHERE name LIKE ?", (f"%{term}%",)).fetchall()
    return jsonify(rows)

@orders_bp.route("/order/<int:order_id>")
def get_order_details(order_id):
    auth_header = request.headers.get("Authorization", "")
    claims = decode_session_jwt(auth_header.replace("Bearer ", ""))
    conn = get_db()
    row = conn.execute("SELECT id, customer_id, total FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not row or str(row[1]) != str(claims.get("sub")):
        return jsonify({"error": "forbidden"}), 403
    return jsonify({"order": row})

@orders_bp.route("/my-orders")
def my_orders():
    auth_header = request.headers.get("Authorization", "")
    claims = decode_session_jwt(auth_header.replace("Bearer ", ""))
    conn = get_db()
    cur = conn.execute("SELECT id, total FROM orders WHERE customer_id = ?", (claims.get("sub"),))
    return jsonify({"orders": cur.fetchall()})

@orders_bp.route("/preview")
def preview_banner():
    msg = request.args.get("msg", "")
    return render_template_string("<div>{{ msg }}</div>", msg=msg)

@orders_bp.route("/carrier-rate", methods=["POST"])
def carrier_rate():
    data = request.get_json(force=True) or {}
    zip_code = validate_search_term(str(data.get("zip", "")))
    resp = requests.get("https://carrier.example.com/rates", params={"zip": zip_code}, timeout=10)
    return jsonify(resp.json())
