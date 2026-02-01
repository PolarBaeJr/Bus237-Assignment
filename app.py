import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "dashboard.db"

app = Flask(__name__)
_db_ready = False


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                value REAL NOT NULL,
                recorded_at DATE NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0)
            )
            """
        )
        conn.commit()


@app.before_request
def bootstrap():
    global _db_ready
    if not _db_ready:
        init_db()
        _db_ready = True


@app.route("/")
def index():
    with get_conn() as conn:
        items = conn.execute(
            "SELECT id, name, quantity FROM items ORDER BY name"
        ).fetchall()
        total_qty = sum(row["quantity"] for row in items)
    return render_template("index.html", items=items, total_qty=total_qty)


@app.post("/api/items")
def add_item():
    payload = request.get_json() or request.form
    name = (payload.get("name") or "").strip()
    qty = payload.get("quantity")

    try:
        qty = int(qty)
    except (TypeError, ValueError):
        return jsonify({"error": "quantity must be an integer"}), 400

    if qty < 0:
        return jsonify({"error": "quantity cannot be negative"}), 400
    if not name:
        return jsonify({"error": "name is required"}), 400

    with get_conn() as conn:
        conn.execute(
            "INSERT INTO items (name, quantity) VALUES (?, ?)",
            (name, qty),
        )
        conn.commit()

    return jsonify({"status": "ok"}), 201


@app.get("/api/items")
def list_items():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, quantity FROM items ORDER BY name"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/seed")
def seed():
    """Quickly populate sample inventory data for demos."""
    sample = [
        ("Notebooks", 25),
        ("Pens", 80),
        ("Staplers", 5),
        ("Markers", 32),
    ]
    with get_conn() as conn:
        conn.executemany(
            "INSERT INTO items (name, quantity) VALUES (?, ?)", sample
        )
        conn.commit()
    return redirect(url_for("index"))


# Legacy paths kept for compatibility
app.add_url_rule("/api/data", view_func=list_items, methods=["GET"])
app.add_url_rule("/api/data", view_func=add_item, methods=["POST"])


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=8000)
