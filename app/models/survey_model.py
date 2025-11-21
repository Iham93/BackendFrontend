from ..extensions import db
from datetime import datetime

class Survey(db.Model):
    __tablename__ = 'survey'
    id = db.Column(db.Integer, primary_key=True)
    nik = db.Column(db.String(20), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    wilayah = db.Column(db.String(50), nullable=False)
    kader = db.Column(db.String(100), nullable=False)
    kalori = db.Column(db.Integer, nullable=False)
    image = db.Column(db.String(255), nullable=True) # Path gambar

    def to_dict(self):
        return {
            'id': self.id,
            'nik': self.nik,
            # Format tanggal jadi String agar mudah dibaca Frontend
            'date': self.date.strftime('%d/%m/%Y'), 
            'wilayah': self.wilayah,
            'kader': self.kader,
            'kalori': f"{self.kalori} kkal", # Format string
            'kalori_int': self.kalori,       # Format angka (untuk hitungan)
            'image': self.image or '/assets/makanan_dummy.jpg'
        }