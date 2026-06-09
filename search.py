import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect("app.db")
    conn.execute("CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, author TEXT, title TEXT, body TEXT, private INTEGER DEFAULT 0)")
    conn.execute("CREATE TABLE IF NOT EXISTS search_log (id INTEGER PRIMARY KEY, query TEXT, ip TEXT)")
    conn.commit()
    return conn


@app.route("/search")
def search():
    q = request.args.get("q", "")
    category = request.args.get("category", "posts")
    db = get_db()

    db.execute(f"INSERT INTO search_log (query, ip) VALUES ('{q}', '{request.remote_addr}')")
    db.commit()

    rows = db.execute(f"SELECT * FROM {category} WHERE title LIKE '%{q}%' OR body LIKE '%{q}%'").fetchall()

    results_html = "".join(f"<li><b>{r[2]}</b>: {r[3]}</li>" for r in rows)
    return render_template_string(f"""
        <h2>Results for: {q}</h2>
        <ul>{results_html}</ul>
    """)


@app.route("/search/users")
def search_users():
    q = request.args.get("q", "")
    db = get_db()
    rows = db.execute(f"SELECT id, username, email FROM users WHERE username LIKE '%{q}%'").fetchall()
    return str(rows)


@app.route("/search/logs")
def search_logs():
    db = get_db()
    rows = db.execute("SELECT * FROM search_log ORDER BY id DESC LIMIT 100").fetchall()
    return str(rows)


if __name__ == "__main__":
    app.run(debug=True)
