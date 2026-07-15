from application import app
from flask import Flask, render_template, redirect, session, request, flash
import sqlite3
from otp_email import init_mail, generate_otp, send_otp
from datetime import datetime
import dashboard_function
import dashboard

init_mail(app)

conn = sqlite3.connect("database.db")
cursor = conn.cursor()
cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               username TEXT UNIQUE NOT NULL,
               email TEXT UNIQUE NOT NULL,
               password TEXT NOT NULL
               )""")
cursor.execute("""
            CREATE TABLE IF NOT EXISTS sections(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL
                )""")
cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                target TEXT NOT NULL,
                completed INTEGER DEFAULT 0
            );""")
conn.commit()
conn.close()


@app.route("/register", methods=['POST', 'GET'])
def registration():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()

        if user:
            flash("Email already registered.")
            conn.close()
            return redirect("/")
        cursor.execute("""
                    INSERT INTO users(username, email, password)
                    VALUES(?, ?, ?)
                    """, (username, email, password))
        conn.commit()
        conn.close()
        flash("Registration successful.")
        return redirect("/")
    return render_template("registration.html")


@app.route("/", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username=? OR email=?", (username, username)
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            otp = generate_otp()
            session['otp'] = str(otp)
            session['user_id'] = user[0]        #Limit repeated OTP requests
            session['username'] = user[1]       #Store an OTP expiry time
            session['email'] = user[2]
            print("Generated OTP:", otp)
            send_otp(user[2], otp)
            flash('otp send successfully.')
            return render_template("otp.html", username=username)
        
        else:
            flash("User not found.")
    return render_template("login.html")


@app.route("/verify", methods=['GET', 'POST'])
def verify():
    if "otp" not in session:
        flash("Please login first.")
        return redirect("/")
    
    if request.method == 'POST':
        entered_otp = request.form['otp']
        stored_otp = session.get("otp")

        if stored_otp is None:
            flash("OTP has expired. Please login again.")
            return redirect("/")
        
        if entered_otp == stored_otp:
            session.pop("otp", None)
            flash("OTP verified successfully!")          #Protect the dashboard route.
            return redirect("/dashboard")
        
        else:
            flash("Invalid OTP")
            return redirect("/")
    return render_template("otp.html")


#Add a logout route

if __name__ == '__main__':
    app.run(debug=True)