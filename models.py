# backend/models.py
from datetime import datetime
from db import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # hashed
    role = db.Column(db.String(20), nullable=False)  # 'donor' or 'ngo'

class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, nullable=False)
    item = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(30), default="available")   # available, picked_up, in_transit, delivered
    safety_check = db.Column(db.String(30), default="pending") # pending, ok, not_ok
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.String(250), nullable=True)

class DonationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food_id = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50))         # picked_up, in_transit, delivered, safety_ok, ...
    note = db.Column(db.String(250), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
