from datetime import datetime
from app.extensions import db

class ChatAI(db.Model):
    """
    Model Database untuk menyimpan riwayat percakapan antara Kader dan AI.
    Menyimpan data rekomendasi gizi yang nantinya ditampilkan di Dashboard.
    """
    __tablename__ = "chat_ai"
    
    # Properti ini penting untuk mencegah 'InvalidRequestError: Table chat_ai is already defined'
    # Sangat berguna saat Flask melakukan reloading otomatis.
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True)

    # Relasi ke Kader / User yang melakukan chat. 
    # Merujuk ke tabel 'users' (jamak) sesuai pembaruan user_model.py.
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Relasi ke data survey spesifik (untuk menarik rekomendasi makanan).
    # Merujuk ke tabel 'surveys' (jamak) sesuai pembaruan survey_model.py.
    survey_id = db.Column(
        db.Integer,
        db.ForeignKey("surveys.id"),
        nullable=True
    )

    # Role chat: membedakan pesan dari pengguna atau jawaban dari AI
    role = db.Column(
        db.Enum("user", "ai", name="chat_role"),
        nullable=False
    )

    # Isi pesan percakapan (Analisis Nutrisi / Saran Menu)
    message = db.Column(db.Text, nullable=False)

    # Waktu pesan dikirim secara otomatis dalam format UTC
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def to_dict(self):
        """
        Mengonversi objek model ke dictionary untuk dikirim sebagai JSON ke Dashboard.
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "survey_id": self.survey_id,
            "role": self.role,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }