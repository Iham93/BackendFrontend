from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    """
    Model Database untuk Pengguna (Mitra dan Kader).
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Identitas Tambahan
    nik = db.Column(db.String(50), unique=True, nullable=True)
    phone_number = db.Column(db.String(50), nullable=True)
    
    # Lokasi Penugasan (Khusus Kader)
    wilayah = db.Column(db.String(100), nullable=True)

    # Level Akses (mitra / kader)
    role = db.Column(db.String(20), default="kader")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "nik": self.nik,
            "phone_number": self.phone_number,
            "wilayah": self.wilayah,
            "role": self.role,
        }