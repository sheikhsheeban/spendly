import os
import re
import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import create_user, get_db, get_user_by_email, init_db, seed_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

with app.app_context():
    init_db()
    seed_db()


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(name, email, password):
    """Return the first validation error message, or None if input is valid."""
    if not name:
        return "Please enter your name."
    if len(name) > 100:
        return "Name must be 100 characters or fewer."
    if not email or not EMAIL_RE.match(email):
        return "Please enter a valid email address."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    return None


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    error = validate_registration(name, email, password)
    if error:
        return render_template("register.html", error=error, name=name, email=email), 400

    try:
        create_user(name, email, password)
    except sqlite3.IntegrityError:
        return render_template(
            "register.html",
            error="An account with that email already exists.",
            name=name,
            email=email,
        ), 400

    flash("Account created — please sign in.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = get_user_by_email(email) if email else None
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template(
            "login.html", error="Invalid email or password.", email=email
        ), 401

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return redirect(url_for("profile"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You've been signed out.", "success")
    return redirect(url_for("login"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    # Sample data — replaced by real queries in Step 5.
    user = {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "initials": "DU",
        "member_since": "November 2026",
    }
    summary = {"total": 6349.25, "count": 8, "top_category": "Shopping"}
    transactions = [
        {"date": "22 Nov 2026", "description": "Gift wrapping", "category": "Other", "amount": 150.0},
        {"date": "18 Nov 2026", "description": "Dinner with friends", "category": "Food", "amount": 280.75},
        {"date": "15 Nov 2026", "description": "New running shoes", "category": "Shopping", "amount": 2499.0},
        {"date": "12 Nov 2026", "description": "Movie tickets", "category": "Entertainment", "amount": 600.0},
        {"date": "8 Nov 2026", "description": "Pharmacy — vitamins", "category": "Health", "amount": 350.0},
        {"date": "5 Nov 2026", "description": "Electricity bill", "category": "Bills", "amount": 1899.0},
        {"date": "3 Nov 2026", "description": "Metro card recharge", "category": "Transport", "amount": 120.5},
        {"date": "1 Nov 2026", "description": "Groceries for the week", "category": "Food", "amount": 450.0},
    ]
    categories = [
        {"name": "Shopping", "amount": 2499.0},
        {"name": "Bills", "amount": 1899.0},
        {"name": "Food", "amount": 730.75},
        {"name": "Entertainment", "amount": 600.0},
        {"name": "Health", "amount": 350.0},
        {"name": "Other", "amount": 150.0},
        {"name": "Transport", "amount": 120.5},
    ]
    return render_template(
        "profile.html",
        user=user,
        summary=summary,
        transactions=transactions,
        categories=categories,
    )


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
