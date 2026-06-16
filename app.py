from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date

app = Flask(__name__)
DB = "todos.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                priority TEXT DEFAULT 'medium',
                due_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        for col, defn in [("priority", "TEXT DEFAULT 'medium'"), ("due_date", "TEXT")]:
            try:
                conn.execute(f"ALTER TABLE todos ADD COLUMN {col} {defn}")
            except Exception:
                pass


@app.route("/")
def index():
    filter_by = request.args.get("filter", "all")
    today = date.today().isoformat()
    with get_db() as conn:
        if filter_by == "active":
            rows = conn.execute("SELECT * FROM todos WHERE done=0 ORDER BY created_at DESC").fetchall()
        elif filter_by == "done":
            rows = conn.execute("SELECT * FROM todos WHERE done=1 ORDER BY created_at DESC").fetchall()
        else:
            rows = conn.execute("SELECT * FROM todos ORDER BY created_at DESC").fetchall()
    return render_template("index.html", todos=rows, filter=filter_by, today=today)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "medium")
    due_date = request.form.get("due_date", "") or None
    if title:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO todos (title, priority, due_date) VALUES (?, ?, ?)",
                (title, priority, due_date)
            )
    return redirect(url_for("index"))


@app.route("/toggle/<int:todo_id>")
def toggle(todo_id):
    with get_db() as conn:
        conn.execute("UPDATE todos SET done = 1 - done WHERE id=?", (todo_id,))
    return redirect(request.referrer or url_for("index"))


@app.route("/delete/<int:todo_id>")
def delete(todo_id):
    with get_db() as conn:
        conn.execute("DELETE FROM todos WHERE id=?", (todo_id,))
    return redirect(request.referrer or url_for("index"))


@app.route("/edit/<int:todo_id>", methods=["GET", "POST"])
def edit(todo_id):
    with get_db() as conn:
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            priority = request.form.get("priority", "medium")
            due_date = request.form.get("due_date", "") or None
            if title:
                conn.execute(
                    "UPDATE todos SET title=?, priority=?, due_date=? WHERE id=?",
                    (title, priority, due_date, todo_id)
                )
            return redirect(url_for("index"))
        todo = conn.execute("SELECT * FROM todos WHERE id=?", (todo_id,)).fetchone()
    return render_template("edit.html", todo=todo)


@app.route("/clear-done")
def clear_done():
    with get_db() as conn:
        conn.execute("DELETE FROM todos WHERE done=1")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    print("App running at http://127.0.0.1:8080")
    app.run(debug=True, port=8080)
