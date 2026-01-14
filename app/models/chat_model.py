# app/models/chat_model.py
from datetime import datetime
from app.extensions import db

class ChatAI(db.Model):
    __tablename__ = "chat_ai" # Harus sama dengan yang di phpMyAdmin

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    survey_id = db.Column(db.Integer, db.ForeignKey("survey.id"), nullable=True)
    role = db.Column(db.String(10), nullable=False) # 'user' atau 'ai'
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)