import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

# Import internal aplikasi
from app.config import Config
from app.extensions import db, migrate, jwt
from app.routes import register_routes

# Memuat variabel lingkungan dari file .env (jika ada)
load_dotenv()

def create_app(config_class=Config):
    """
    Fungsi Factory untuk menginisialisasi aplikasi Flask.
    """
    app = Flask(__name__)
    
    # 1. Konfigurasi Aplikasi
    # Mengambil pengaturan dari class Config (DB URI, dll)
    app.config.from_object(config_class)
    
    # Memastikan JWT Secret Key tersedia dari environment atau fallback ke default
    app.config["JWT_SECRET_KEY"] = os.getenv(
        "JWT_SECRET_KEY", "super-secret-key"
    )

    # 2. Inisialisasi Ekstensi
    # Mengaktifkan Database (SQLAlchemy), Migrate (Alembic), dan JWT Manager
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # 3. Konfigurasi CORS (Cross-Origin Resource Sharing)
    # Sangat penting agar Dashboard React (localhost:3000) bisa melakukan request ke API ini.
    # Konfigurasi ini mengizinkan header Authorization (Bearer Token) dan Content-Type JSON.
    CORS(app, resources={r"/*": {
        "origins": "*",
        "allow_headers": ["Content-Type", "Authorization"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    }})

    # 4. Route untuk melayani file statis (Upload Foto Makanan)
    # Memungkinkan akses via URL: http://localhost:5000/uploads/nama_file.jpg
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        # Mengambil file dari folder 'uploads' yang berada di root project (sejajar dengan folder app)
        return send_from_directory(os.path.join(app.root_path, '..', 'uploads'), filename)

    # 5. Registrasi Semua Blueprint Route
    # Ini akan mendaftarkan /api/surveys, /api/users, dll yang ada di app/routes/__init__.py
    register_routes(app)

    return app