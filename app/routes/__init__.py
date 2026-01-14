from .user_routes import user_bp
from .survey_routes import survey_bp
from .chat_routes import chat_bp
from .food_detect_routes import food_bp
from .analytics_routes import analytics_bp   # ⬅️ TAMBAHAN

def register_routes(app):
    app.register_blueprint(user_bp, url_prefix="/api")
    app.register_blueprint(survey_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(food_bp, url_prefix="/api")
    app.register_blueprint(analytics_bp, url_prefix="/api")  # ⬅️ TAMBAHAN
