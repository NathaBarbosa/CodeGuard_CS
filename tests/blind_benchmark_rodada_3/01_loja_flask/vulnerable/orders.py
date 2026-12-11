import sqlite3
import requests
from flask import Blueprint, request, jsonify, render_template_string
from auth_service import decode_session_jwt

orders_bp = Blueprint("orders", __name__)

def get_db():
    return sqlite3.connect("store.db")

@orders_bp.route("/search")
def search_products():
    term = request.args.get("q", "")
    conn = get_db()
    query = "SELECT id, name, price FROM products WHERE name LIKE '%" + term + "%'"
    rows = conn.execute(query).fetchall()
    return jsonify(rows)

@orders_bp.route("/order/<int:order_id>")
def get_order_details(order_id):
    conn = get_db()
    cur = conn.execute("SELECT id, customer_id, total FROM orders WHERE id = ?", (order_id,))
    row = cur.fetchone()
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
    tpl = "<div>" + msg + "</div>"
    return render_template_string(tpl)

@orders_bp.route("/carrier-rate", methods=["POST"])
def carrier_rate():
    data = request.get_json(force=True)
    resp = requests.get("https://carrier.example.com/rates?zip=" + data.get("zip", ""), verify=False)
    return jsonify(resp.json())
