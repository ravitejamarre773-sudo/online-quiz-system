
from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "online_quiz_secret_key_2026"

DATABASE = "students.db"


# Create database and student table
def create_database():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Student Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        phone = request.form["phone"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if not name or not email or not phone:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DATABASE)

            conn.execute("""
                INSERT INTO students
                (name, email, phone, password)
                VALUES (?, ?, ?, ?)
            """, (name, email, phone, hashed_password))

            conn.commit()
            conn.close()

            flash("Registration successful! Your account is created.", "success")
            return redirect(url_for("register"))

        except sqlite3.IntegrityError:
            flash("This email is already registered!", "error")
            return redirect(url_for("register"))

    return render_template("register.html")


# Student Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE)

        student = conn.execute(
            "SELECT id, name, email, password FROM students WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if student and check_password_hash(student[3], password):
            session["student_id"] = student[0]
            session["student_name"] = student[1]

            flash("Login successful! Welcome.", "success")
            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


# Student Quiz Page
@app.route("/quiz")
def quiz():
    return render_template("quiz.html")

    # Submit Quiz
@app.route("/submit_quiz", methods=["POST"])
def submit_quiz():
    correct_answers = {
        "q1": "a",
        "q2": "b",
        "q3": "c",
        "q4": "a",
        "q5": "c"
    }

    score = 0

    for question, answer in correct_answers.items():
        if request.form.get(question) == answer:
            score += 1

    return render_template(
    "result.html",
    score=score,
    total=len(correct_answers)
)

if __name__ == "__main__":
    create_database()
    app.run(debug=True)

