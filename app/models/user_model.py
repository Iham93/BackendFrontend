# backend101/app/models/user_model.py
from ..extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # --- KOLOM BARU ---
    nik = db.Column(db.String(20), nullable=True)          # Menyimpan NIK
    phone_number = db.Column(db.String(20), nullable=True) # Menyimpan No HP

    def __init__(self, full_name, email, password, nik=None, phone_number=None):
        self.full_name = full_name
        self.email = email
        self.set_password(password)
        self.nik = nik
        self.phone_number = phone_number

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'nik': self.nik,                # Kirim balik NIK
            'phone_number': self.phone_number # Kirim balik No HP
        }