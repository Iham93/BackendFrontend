from datetime import datetime
from app.extensions import db

class Survey(db.Model):
    """
    Model Database untuk menyimpan data survei gizi balita.
    Terhubung dengan tabel 'users' melalui user_id.
    """
    __tablename__ = "surveys"

    # =====================
    # PRIMARY KEY & RELASI
    # =====================
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"), 
        nullable=False
    )

    # =====================
    # DATA IDENTITAS & BALITA
    # =====================
    nama_balita = db.Column(db.String(100), nullable=False)
    nik = db.Column(db.String(20), nullable=True) 
    nomor_wa = db.Column(db.String(20), nullable=True) 
    usia_bulan = db.Column(db.Integer, nullable=False)
    berat_badan = db.Column(db.Float)
    tinggi_badan = db.Column(db.Float)

    # =====================
    # LOKASI / KADER
    # =====================
    wilayah = db.Column(db.String(100)) # Menyimpan asal posyandu
    kader_nama = db.Column(db.String(100)) # Nama kader yang menginput

    # =====================
    # DATA MULTI-SESI (UPDATE BARU)
    # =====================
    waktu_makan = db.Column(db.String(20), default='Pagi') # Pagi / Siang / Sore
    group_id = db.Column(db.String(50), nullable=True)     # ID pengelompokan harian

    # =====================
    # HASIL GIZI & YOLO
    # =====================
    hasil_deteksi = db.Column(db.JSON) 
    total_kalori = db.Column(db.Float)
    total_protein = db.Column(db.Float)
    status_gizi = db.Column(db.String(50))

    # =====================
    # AI INSIGHT POSYANDU
    # =====================
    ai_risk = db.Column(db.String(20)) # normal / warning / critical
    ai_summary = db.Column(db.Text) # Ringkasan saran dari AI

    # =====================
    # MEDIA & META
    # =====================
    image_path = db.Column(db.String(255))
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def to_dict(self):
        """
        Mengonversi objek model ke dictionary (JSON) untuk API.
        Sangat penting untuk menyertakan waktu_makan agar React tidak error saat mapping.
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nama_balita": self.nama_balita,
            "nik": self.nik,
            "nomor_wa": self.nomor_wa,
            "usia_bulan": self.usia_bulan,
            "berat_badan": self.berat_badan,
            "tinggi_badan": self.tinggi_badan,
            "wilayah": self.wilayah,
            "kader_nama": self.kader_nama,
            "waktu_makan": self.waktu_makan, # Sesi makan (Pagi/Siang/Sore)
            "group_id": self.group_id,       # Pengelompokan harian
            "total_kalori": self.total_kalori,
            "total_protein": self.total_protein,
            "status_gizi": self.status_gizi,
            "ai_risk": self.ai_risk,
            "ai_summary": self.ai_summary,
            "hasil_deteksi": self.hasil_deteksi,
            "image_path": self.image_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }