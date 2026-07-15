from application import app
from datetime import datetime
from flask import flash, render_template, session, redirect
from dashboard_function import get_db


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT completed FROM tasks INNER JOIN sections ON tasks.section_id = sections.id WHERE sections.user_id=?",
    (session["user_id"],))
    tasks = cursor.fetchall()
    conn.close()

    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    pending = total - completed
    percentage = round(completed * 100 / total) if total else 0

    return render_template("home.html", username=session["username"],
        today=datetime.now(),
        total=total,
        pending=pending,
        percentage=percentage
    )