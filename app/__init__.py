from flask import Flask
from .config import Config
from .extensions import db, migrate, cors, jwt
from .routes.user_routes import user_bp
from .routes.survey_routes import survey_bp # <--- Import Baru

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    app.config["JWT_SECRET_KEY"] = "super-secret-key-ganti-nanti"

    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, supports_credentials=True)
    jwt.init_app(app)

    # Register blueprints
    app.register_blueprint(user_bp, url_prefix='/api')
    app.register_blueprint(survey_bp, url_prefix='/api') # <--- Register Baru

    return app