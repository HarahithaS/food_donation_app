# backend/donor_routes.py
from flask import Blueprint, session, request, render_template, redirect, url_for, flash
from models import Food
from db import db

donor = Blueprint("donor", __name__, template_folder="../templates")

@donor.route("/donor/home")
def donor_home():
    if not session.get("user_id") or session.get("role") != "donor":
        return redirect(url_for("auth.login"))
    return render_template("donor_home.html")

@donor.route("/donor/add_food", methods=["GET", "POST"])
def add_food():
    if not session.get("user_id") or session.get("role") != "donor":
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        item = request.form.get("item", "").strip()
        quantity = request.form.get("quantity", "").strip()
        address = request.form.get("address", "").strip() or None
        lat = request.form.get("latitude") or None
        lon = request.form.get("longitude") or None

        try:
            latf = float(lat) if lat not in (None, "", "null") else None
            lonf = float(lon) if lon not in (None, "", "null") else None
        except ValueError:
            latf = lonf = None

        if not item:
            flash("Item required")
            return render_template("add_food.html")

        f = Food(
            donor_id=session["user_id"],
            item=item,
            quantity=quantity or "1",
            address=address,
            latitude=latf,
            longitude=lonf,
            status="available",
            safety_check="pending"
        )
        db.session.add(f)
        db.session.commit()
        flash("Food added")
        return redirect(url_for("donor.donor_list"))

    return render_template("add_food.html")

@donor.route("/donor/list")
def donor_list():
    if not session.get("user_id") or session.get("role") != "donor":
        return redirect(url_for("auth.login"))
    foods = Food.query.filter_by(donor_id=session["user_id"]).all()
    return render_template("donor_list.html", foods=foods)
