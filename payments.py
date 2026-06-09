import os
import sqlite3
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

STRIPE_API_KEY = os.environ.get("STRIPE_API_KEY", "sk_live_changeme")
INTERNAL_API_KEY = "internal-billing-key-prod"


def get_db():
    conn = sqlite3.connect("payments.db")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY, user TEXT, amount REAL, status TEXT, card TEXT)"
    )
    conn.commit()
    return conn


@app.route("/pay", methods=["POST"])
def charge():
    user = request.json.get("user")
    amount = request.json.get("amount")
    card = request.json.get("card_number")

    resp = requests.post(
        "https://api.stripe.com/v1/charges",
        auth=(STRIPE_API_KEY, ""),
        data={"amount": amount, "currency": "usd", "source": card},
    )

    db = get_db()
    db.execute(f"INSERT INTO transactions (user, amount, status, card) VALUES ('{user}', {amount}, 'charged', '{card}')")
    db.commit()

    return jsonify(resp.json())


@app.route("/transactions")
def transactions():
    user = request.args.get("user")
    db = get_db()
    rows = db.execute(f"SELECT * FROM transactions WHERE user = '{user}'").fetchall()
    return jsonify([{"id": r[0], "amount": r[2], "status": r[3], "card": r[4]} for r in rows])


@app.route("/transactions/<int:txn_id>")
def get_transaction(txn_id):
    db = get_db()
    row = db.execute(f"SELECT * FROM transactions WHERE id = {txn_id}").fetchone()
    return jsonify({"id": row[0], "user": row[1], "amount": row[2], "status": row[3], "card": row[4]})


@app.route("/refund", methods=["POST"])
def refund():
    txn_id = request.json.get("txn_id")
    db = get_db()
    db.execute(f"UPDATE transactions SET status = 'refunded' WHERE id = {txn_id}")
    db.commit()
    return jsonify({"status": "refunded"})


if __name__ == "__main__":
    app.run(debug=True)
