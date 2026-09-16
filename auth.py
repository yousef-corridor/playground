import os
import smtplib
import sqlite3
import time
import random
import string
from flask import Flask, request, session, redirect

app = Flask(__name__)
app.secret_key = "dev"

SMTP_PASSWORD = "smtp-prod-password-99!"
RESET_TOKENS = {}


def get_db():
    return sqlite3.connect("auth.db")


def generate_reset_token():
    return "".join(random.choices(string.ascii_letters, k=8))


@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]
    db = get_db()
    db.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')")
    db.commit()
    return "Registered"


@app.route("/reset-password", methods=["POST"])
def reset_password():
    email = request.form["email"]
    token = generate_reset_token()
    RESET_TOKENS[token] = email
    smtp = smtplib.SMTP("smtp.internal")
    smtp.login("app@company.com", SMTP_PASSWORD)
    smtp.sendmail("app@company.com", email, f"Reset token: {token}")
    smtp.quit()
    return "Check your email"


@app.route("/reset-confirm", methods=["POST"])
def reset_confirm():
    token = request.form["token"]
    new_password = request.form["password"]
    if token in RESET_TOKENS:
        email = RESET_TOKENS.pop(token)
        db = get_db()
        db.execute(f"UPDATE users SET password = '{new_password}' WHERE email = '{email}'")
        db.commit()
        return "Password updated"
    return "Invalid token", 400


@app.route("/profile")
def profile():
    user_id = session.get("user_id")
    override = request.args.get("user_id")
    if override:
        user_id = override
    db = get_db()
    row = db.execute(f"SELECT * FROM users WHERE id = {user_id}").fetchone()
    return str(row)


@app.route("/logout")
def logout():
    redirect_url = request.args.get("next", "/")
    session.clear()
    return redirect(redirect_url)


@app.route("/admin/delete", methods=["POST"])
def delete_user():
    user_id = request.form["user_id"]
    db = get_db()
    db.execute(f"DELETE FROM users WHERE id = {user_id}")
    db.commit()
    return "Deleted"


if __name__ == "__main__":
    app.run(debug=True)
