import requests
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

WEBHOOK_SECRET = "wh-secret-prod-4321"


def get_db():
    conn = sqlite3.connect("notifications.db")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, user TEXT, message TEXT, channel TEXT)"
    )
    conn.commit()
    return conn


@app.route("/notify", methods=["POST"])
def notify():
    user = request.json.get("user")
    message = request.json.get("message")
    channel = request.json.get("channel")
    webhook_url = request.json.get("webhook_url")

    db = get_db()
    db.execute(f"INSERT INTO notifications (user, message, channel) VALUES ('{user}', '{message}', '{channel}')")
    db.commit()

    if webhook_url:
        requests.post(webhook_url, json={"user": user, "message": message}, headers={"X-Secret": WEBHOOK_SECRET})

    return jsonify({"status": "sent"})


@app.route("/notifications")
def list_notifications():
    user = request.args.get("user")
    db = get_db()
    rows = db.execute(f"SELECT * FROM notifications WHERE user = '{user}'").fetchall()
    return jsonify([{"id": r[0], "message": r[2], "channel": r[3]} for r in rows])


@app.route("/notifications/<int:notif_id>/delete", methods=["POST"])
def delete_notification(notif_id):
    db = get_db()
    db.execute(f"DELETE FROM notifications WHERE id = {notif_id}")
    db.commit()
    return "Deleted"


if __name__ == "__main__":
    app.run(debug=True)
