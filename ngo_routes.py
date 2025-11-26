# backend/ngo_routes.py
from flask import Blueprint, request, render_template, jsonify, session, redirect, url_for
from models import Food, DonationLog
from db import db
from datetime import datetime

ngo = Blueprint("ngo", __name__, template_folder="../templates")

@ngo.route("/ngo/home")
def ngo_home():
    if not session.get("user_id") or session.get("role") != "ngo":
        return redirect(url_for("auth.login"))
    return render_template("ngo_home.html")

@ngo.route("/ngo/api/available_foods")
def api_available_foods():
    foods = Food.query.all()
    result = []
    for f in foods:
        result.append({
            "id": f.id,
            "item": f.item,
            "quantity": f.quantity,
            "address": f.address,
            "latitude": f.latitude,
            "longitude": f.longitude,
            "status": f.status,
            "safety_check": f.safety_check
        })
    return jsonify(result)

@ngo.route("/ngo/api/update_status", methods=["POST"])
def api_update_status():
    if not session.get("user_id") or session.get("role") != "ngo":
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json() or request.form
    food_id = data.get("food_id")
    new_status = data.get("status")
    note = data.get("note", None)
    lat = data.get("latitude", None)
    lon = data.get("longitude", None)

    if not food_id or not new_status:
        return jsonify({"error": "food_id and status required"}), 400

    food = Food.query.get(food_id)
    if not food:
        return jsonify({"error": "food not found"}), 404

    # Update food status/safety_check
    if new_status in ("picked_up", "in_transit", "delivered"):
        food.status = new_status
    if new_status == "safety_ok":
        food.safety_check = "ok"
    if new_status == "safety_not_ok":
        food.safety_check = "not_ok"

    try:
        latf = float(lat) if lat not in (None, "", "null") else None
        lonf = float(lon) if lon not in (None, "", "null") else None
    except ValueError:
        latf = lonf = None

    log = DonationLog(
        food_id=food.id,
        status=new_status,
        note=note,
        latitude=latf,
        longitude=lonf,
        timestamp=datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({"ok": True, "log_id": log.id})

@ngo.route("/ngo/api/logs/<int:food_id>")
def api_logs(food_id):
    logs = DonationLog.query.filter_by(food_id=food_id).order_by(DonationLog.timestamp.asc()).all()
    out = []
    for l in logs:
        out.append({
            "id": l.id,
            "status": l.status,
            "note": l.note,
            "latitude": l.latitude,
            "longitude": l.longitude,
            "timestamp": l.timestamp.isoformat()
        })
    return jsonify(out)
