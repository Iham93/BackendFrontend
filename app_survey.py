from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

# ======================================================
# LOAD ENV
# ======================================================
load_dotenv()

# ======================================================
# IMPORT CONFIG & EXTENSIONS
# ======================================================
from app.config import Config
from app.extensions import db, migrate, jwt

# ======================================================
# IMPORT ALL BLUEPRINTS
# ======================================================
from app.routes import (
    user_bp,
    survey_bp,
    chat_bp,
    food_bp
)

# ======================================================
# CREATE APP
# ======================================================
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # JWT Config
    app.config["JWT_SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "super-secret-key-ganti-nanti"
    )

    # Init Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Enable CORS (Flutter / Web boleh akses)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ==================================================
    # REGISTER ALL API ROUTES
    # ==================================================
    app.register_blueprint(user_bp, url_prefix="/api")
    app.register_blueprint(survey_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(food_bp, url_prefix="/api")  # 🔥 YOLO API

    return app


# ======================================================
# RUN SERVER
# ======================================================
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
