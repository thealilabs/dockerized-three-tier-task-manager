import os
import time

import mysql.connector
from flask import Flask, jsonify, request
from flask_cors import CORS
from mysql.connector import pooling

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "taskuser"),
    "password": os.getenv("DB_PASSWORD", "taskpass"),
    "database": os.getenv("DB_NAME", "tasksdb"),
}

pool = None


def init_pool(retries=20, delay=3):
    """Create the connection pool, retrying while MySQL starts up."""
    global pool
    for attempt in range(retries):
        try:
            pool = pooling.MySQLConnectionPool(
                pool_name="tasks_pool", pool_size=5, **DB_CONFIG
            )
            return
        except mysql.connector.Error as err:
            print(f"DB not ready (attempt {attempt + 1}/{retries}): {err}")
            time.sleep(delay)
    raise RuntimeError("Could not connect to the database")


def row_to_task(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"].isoformat() if row["created_at"] else None,
        "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
    }


@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = pool.get_connection()
        conn.ping()
        conn.close()
        return jsonify(status="ok", database="up")
    except Exception as err:
        return jsonify(status="error", database=str(err)), 503


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    conn = pool.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        return jsonify([row_to_task(r) for r in cur.fetchall()])
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    conn = pool.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        row = cur.fetchone()
        if not row:
            return jsonify(error="Task not found"), 404
        return jsonify(row_to_task(row))
    finally:
        conn.close()


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400

    conn = pool.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "INSERT INTO tasks (title, description, completed) VALUES (%s, %s, %s)",
            (title, data.get("description"), bool(data.get("completed", False))),
        )
        conn.commit()
        cur.execute("SELECT * FROM tasks WHERE id = %s", (cur.lastrowid,))
        return jsonify(row_to_task(cur.fetchone())), 201
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    conn = pool.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        existing = cur.fetchone()
        if not existing:
            return jsonify(error="Task not found"), 404

        title = (data.get("title", existing["title"]) or "").strip()
        if not title:
            return jsonify(error="title cannot be empty"), 400

        cur.execute(
            "UPDATE tasks SET title = %s, description = %s, completed = %s WHERE id = %s",
            (
                title,
                data.get("description", existing["description"]),
                bool(data.get("completed", existing["completed"])),
                task_id,
            ),
        )
        conn.commit()
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        return jsonify(row_to_task(cur.fetchone()))
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = pool.get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify(error="Task not found"), 404
        return "", 204
    finally:
        conn.close()


# Runs once per process at import time, so it works under gunicorn and `python app.py`.
init_pool()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
