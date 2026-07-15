from application import app
from flask import flash, render_template, request, redirect, session
import sqlite3
from datetime import datetime


def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/tasks", methods=['POST', 'GET'])
def tasks():

    if "user_id" not in session:
        return redirect("/")
    today = datetime.now()
    if request.method == "POST":
        name = request.form["section_name"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(""" SELECT * FROM sections WHERE user_id = ? """, (session["user_id"],))
    sections = cursor.fetchall()

    section_list = []

    for section in sections:
        cursor.execute(""" SELECT * FROM tasks WHERE section_id = ? """, (section["id"],))
        tasks = cursor.fetchall()
        section_list.append({ "id": section["id"], "name": section["name"], "tasks": tasks })
    conn.close()
    return render_template("task.html", today=today, sections=section_list)


@app.route("/add_section", methods=["POST", "GET"])
def add_section():

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(""" INSERT INTO sections(user_id,name) VALUES(?,?)""", ( session["user_id"], request.form["section_name"] ))
    conn.commit()
    conn.close()
    return redirect("/tasks")


@app.route("/delete_section/<int:section_id>", methods=["POST", "GET"])
def delete_section(section_id):

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(""" DELETE FROM tasks WHERE section_id=? """, (section_id,))
    cursor.execute(""" DELETE FROM sections WHERE id=?""", (section_id,))
    conn.commit()
    conn.close()
    return redirect("/tasks")


@app.route("/edit_section/<int:section_id>", methods=["GET","POST"])
def edit_section(section_id):

    conn = get_db()
    cursor = conn.cursor()
    if request.method=="POST":
        name = request.form["section_name"]
        cursor.execute(" UPDATE sections SET name=? WHERE id=? ", ( name, section_id ))
        conn.commit()
        conn.close()
        return redirect("/tasks")

    cursor.execute(" SELECT * FROM sections WHERE id=? ",(section_id,))
    section=cursor.fetchone()
    conn.close()
    return render_template("edit_section.html", section=section)


@app.route("/add_task", methods=["POST", "GET"])
def add_task():

    conn=get_db()
    cursor=conn.cursor()
    cursor.execute(" INSERT INTO tasks ( section_id, name, target, completed ) VALUES(?,?,?,0)",
    ( request.form["section_id"], request.form["task_name"], request.form["target"] ))
    conn.commit()
    conn.close()
    return redirect("/tasks")


@app.route("/delete_task/<int:task_id>", methods=["POST", "GET"])
def delete_task(task_id):

    conn=get_db()
    cursor=conn.cursor()

    cursor.execute(" DELETE FROM tasks WHERE id=? ",(task_id,))
    conn.commit()
    conn.close()
    return redirect("/tasks")


@app.route("/edit_task/<int:task_id>", methods=["GET","POST"])
def edit_task(task_id):

    conn=get_db()
    cursor=conn.cursor()

    if request.method=="POST":

        cursor.execute(" UPDATE tasks SET name=?, target=? WHERE id=? ",
        ( request.form["task_name"], request.form["target"], task_id ))
        conn.commit()
        conn.close()
        return redirect("/tasks")

    cursor.execute(" SELECT * FROM tasks WHERE id=? ",(task_id,))
    task=cursor.fetchone()
    conn.close()
    return render_template("edit_task.html", task=task)


@app.route("/complete_task/<int:task_id>", methods=["POST", "GET"])
def complete_task(task_id):

    conn=get_db()
    cursor=conn.cursor()
    cursor.execute(" SELECT completed FROM tasks WHERE id=?",(task_id,))

    task=cursor.fetchone()
    if task["completed"]==0:
        completed=1
    else:
        completed=0
    cursor.execute(" UPDATE tasks SET completed=? WHERE id=? ", ( completed, task_id ))
    conn.commit()
    conn.close()
    return redirect("/tasks")