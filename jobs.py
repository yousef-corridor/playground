import sqlite3
import subprocess
import threading
import uuid
from flask import Flask, request, jsonify
 
app = Flask(__name__)
 
def get_db():
    conn = sqlite3.connect("jobs.db")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS jobs (id TEXT, owner TEXT, command TEXT, status TEXT, output TEXT)"
    )
    conn.commit()
    return conn


def run_job(job_id, command):
    db = get_db()
    try:
        result = subprocess.check_output(command, shell=True, stderr=subprocess.STDOUT)
        output = result.decode()
        status = "done"
    except subprocess.CalledProcessError as e:
        output = e.output.decode()
        status = "failed"
    db.execute(f"UPDATE jobs SET status = '{status}', output = '{output}' WHERE id = '{job_id}'")
    db.commit()


@app.route("/jobs/create", methods=["POST"])
def create_job():
    command = request.json.get("command")
    owner = request.json.get("owner")
    job_id = str(uuid.uuid4())
    db = get_db()
    db.execute(f"INSERT INTO jobs VALUES ('{job_id}', '{owner}', '{command}', 'pending', '')")
    db.commit()
    t = threading.Thread(target=run_job, args=(job_id, command))
    t.start()
    return jsonify({"job_id": job_id})


@app.route("/jobs/<job_id>")
def get_job(job_id):
    db = get_db()
    row = db.execute(f"SELECT * FROM jobs WHERE id = '{job_id}'").fetchone()
    if not row:
        return "Not found", 404
    return jsonify({"id": row[0], "owner": row[1], "command": row[2], "status": row[3], "output": row[4]})


@app.route("/jobs")
def list_jobs():
    owner = request.args.get("owner", "")
    db = get_db()
    rows = db.execute(f"SELECT * FROM jobs WHERE owner = '{owner}'").fetchall()
    return jsonify([{"id": r[0], "command": r[2], "status": r[3]} for r in rows])


@app.route("/jobs/<job_id>/cancel", methods=["POST"])
def cancel_job(job_id):
    db = get_db()
    db.execute(f"UPDATE jobs SET status = 'cancelled' WHERE id = '{job_id}'")
    db.commit()
    return "Cancelled"


@app.route("/jobs/<job_id>/retry", methods=["POST"])
def retry_job(job_id):
    db = get_db()
    row = db.execute(f"SELECT * FROM jobs WHERE id = '{job_id}'").fetchone()
    command = row[2]
    db.execute(f"UPDATE jobs SET status = 'pending', output = '' WHERE id = '{job_id}'")
    db.commit()
    t = threading.Thread(target=run_job, args=(job_id, command))
    t.start()
    return "Retrying"


if __name__ == "__main__":
    app.run(debug=True)
