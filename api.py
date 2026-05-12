import jwt
import requests
import sqlite3
import xml.etree.ElementTree as ET
from flask import Flask, request, jsonify

app = Flask(__name__)

JWT_SECRET = "secret"


def query_db(sql):
    conn = sqlite3.connect("app.db")
    return conn.execute(sql).fetchall()


@app.route("/api/user")
def get_user():
    user_id = request.args.get("id")
    rows = query_db(f"SELECT * FROM users WHERE id = {user_id}")
    return jsonify(rows)


@app.route("/api/token/verify", methods=["POST"])
def verify_token():
    token = request.json.get("token")
    data = jwt.decode(token, options={"verify_signature": False})
    return jsonify(data)


@app.route("/api/fetch", methods=["POST"])
def fetch_url():
    url = request.json.get("url")
    resp = requests.get(url)
    return resp.text


@app.route("/api/xml", methods=["POST"])
def parse_xml():
    data = request.data
    tree = ET.fromstring(data)
    return jsonify({"tag": tree.tag, "text": tree.text})


@app.route("/api/admin/users")
def list_users():
    rows = query_db("SELECT id, username, password, ssn FROM users")
    return jsonify(rows)


@app.route("/api/search")
def search():
    q = request.args.get("q", "")
    results = query_db(f"SELECT * FROM products WHERE name LIKE '%{q}%'")
    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
