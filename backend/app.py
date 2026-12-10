
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from recommendation import recommend_courses
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "skillbloom_secret_key"

DATABASE = os.path.join(os.path.dirname(__file__), "students.db")


# Create database table
def init_db():
    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# Welcome page (First page)
@app.route("/")
def welcome():
    return render_template("welcome.html")


# Login page
@app.route("/login", methods=["GET"])
def login():
    return render_template("login.html")


# User registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not email or not password:
            return render_template("register.html", error="Please fill all fields.")

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match!")

        if len(password) < 6:
            return render_template("register.html", error="Password must contain at least 6 characters.")

        try:
            connection = sqlite3.connect(DATABASE)

            connection.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, generate_password_hash(password))
            )

            connection.commit()
            connection.close()

            return redirect(url_for("login", registered="success"))

        except sqlite3.IntegrityError:
            return render_template("register.html", error="This email is already registered!")

    return render_template("register.html")


# Login verification
@app.route("/login", methods=["POST"])
def user_login():

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    connection.close()

    if user and check_password_hash(user["password"], password):
        session["email"] = email
        return redirect(url_for("home"))

    return render_template("login.html", error="Invalid email or password!")


# Home page
@app.route("/home")
def home():

    if "email" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        email=session["email"]
    )


# Course recommendations
@app.route("/recommend", methods=["POST"])
def recommend():

    if "email" not in session:
        return redirect(url_for("login"))

    domain = request.form.get("domain", "")
    skills = request.form.get("skills", "")

    courses = recommend_courses(domain, skills)

    return render_template(
        "result.html",
        email=session["email"],
        domain=domain,
        skills=skills,
        courses=courses
    )


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("welcome"))


init_db()


if __name__ == "__main__":
    app.run(debug=True)
