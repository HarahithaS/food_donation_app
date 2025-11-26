# backend/app.py
from flask import Flask
from db import db
from flask_bcrypt import Bcrypt

def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.secret_key = "dev_secret_change_me"

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///food.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    bcrypt = Bcrypt(app)  # makes bcrypt available if needed elsewhere

    # import blueprints after app created
    from auth import auth as auth_bp
    from donor_routes import donor as donor_bp
    from ngo_routes import ngo as ngo_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(ngo_bp)

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
