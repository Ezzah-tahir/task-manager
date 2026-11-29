import os

import psycopg
from psycopg.rows import dict_row
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, abort, jsonify,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret")

TITLE_MAX = 100
DESC_MAX = 500


def get_connection():
    """Open a new database connection using environment variables."""
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        row_factory=dict_row,
        connect_timeout=5,
    )


def validate(title, description):
    """Return an error message, or None if the input is valid."""
    if not title:
        return "Title is required."
    if len(title) > TITLE_MAX:
        return f"Title must be at most {TITLE_MAX} characters."
    if len(description) > DESC_MAX:
        return f"Description must be at most {DESC_MAX} characters."
    return None


@app.route("/")
def index():
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, title, description, completed, created_at "
            "FROM tasks ORDER BY created_at DESC, id DESC"
        )
        tasks = cur.fetchall()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    error = validate(title, description)
    if error:
        flash(error, "error")
        return redirect(url_for("index"))

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tasks (title, description) VALUES (%s, %s)",
            (title, description),
        )
    flash("Task added.", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, title, description, completed FROM tasks WHERE id = %s",
            (task_id,),
        )
        task = cur.fetchone()
        if task is None:
            abort(404)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()

            error = validate(title, description)
            if error:
                flash(error, "error")
                task["title"], task["description"] = title, description
                return render_template("edit.html", task=task)

            cur.execute(
                "UPDATE tasks SET title = %s, description = %s WHERE id = %s",
                (title, description, task_id),
            )
            flash("Task updated.", "success")
            return redirect(url_for("index"))

    return render_template("edit.html", task=task)


@app.route("/complete/<int:task_id>", methods=["POST"])
def toggle_complete(task_id):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE tasks SET completed = NOT completed WHERE id = %s",
            (task_id,),
        )
        if cur.rowcount == 0:
            abort(404)
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        if cur.rowcount == 0:
            abort(404)
    flash("Task deleted.", "success")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Used later by Docker's HEALTHCHECK. Verifies the DB is reachable."""
    try:
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return jsonify(status="ok"), 200
    except Exception:
        return jsonify(status="unhealthy"), 503


if __name__ == "__main__":
    # Local development only. In Docker, Gunicorn will run the app instead.
    app.run(host="0.0.0.0", port=5000, debug=True)