# backend/auth.py
from flask import Blueprint, request, session, redirect, render_template, url_for, flash
from models import User
from db import db
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()
auth = Blueprint("auth", __name__, template_folder="../templates")

@auth.route("/")
def root():
    if session.get("user_id"):
        role = session.get("role")
        if role == "donor":
            return redirect(url_for("donor.donor_home"))
        return redirect(url_for("ngo.ngo_home"))
    return redirect(url_for("auth.login"))

@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        raw_pw = request.form["password"]
        role = request.form["role"]
        if not username or not raw_pw:
            flash("Username and password required")
            return render_template("register.html")
        if User.query.filter_by(username=username).first():
            flash("Username already exists")
            return render_template("register.html")
        hashed = bcrypt.generate_password_hash(raw_pw).decode("utf-8")
        u = User(username=username, password=hashed, role=role)
        db.session.add(u)
        db.session.commit()
        flash("Registered — please login")
        return redirect(url_for("auth.login"))
    return render_template("register.html")

@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        raw_pw = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, raw_pw):
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role
            if user.role == "donor":
                return redirect(url_for("donor.donor_home"))
            return redirect(url_for("ngo.ngo_home"))
        flash("Invalid credentials")
    return render_template("login.html")

@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
