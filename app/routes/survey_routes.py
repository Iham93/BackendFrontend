# backend101/app/routes/survey_routes.py

from flask import Blueprint, jsonify, request
from sqlalchemy import func
from ..models.survey_model import Survey
from ..extensions import db
from datetime import datetime

survey_bp = Blueprint('survey_bp', __name__)

# 1. GET ALL SURVEYS (Untuk Tabel Data Survei)
@survey_bp.route('/surveys', methods=['GET'])
def get_surveys():
    try:
        # Ambil semua data, urutkan terbaru
        surveys = Survey.query.order_by(Survey.date.desc()).all()
        output = [s.to_dict() for s in surveys]
        return jsonify(output), 200
    except Exception as e:
        print(e)
        return jsonify({"error": "Gagal mengambil data survei"}), 500

# 2. DATA CHART (Endpoint Baru untuk Grafik)
@survey_bp.route('/surveys/chart-data', methods=['GET'])
def get_chart_data():
    try:
        # Query: Kelompokkan berdasarkan tanggal, hitung rata-rata kalori
        # Ambil 7 hari terakhir yang ada datanya
        results = db.session.query(
            Survey.date, 
            func.avg(Survey.kalori)
        ).group_by(Survey.date).order_by(Survey.date.desc()).limit(7).all()

        # Format data agar mudah dibaca frontend (dibalik agar urut dari kiri ke kanan)
        # output: [{'label': '01/10', 'value': 540}, ...]
        chart_data = [
            {
                "label": r[0].strftime('%d/%m'), # Ambil Tanggal & Bulan saja
                "value": int(r[1])               # Rata-rata kalori (bulatkan int)
            } 
            for r in results
        ][::-1] # Reverse agar urutan tanggal menaik (lama -> baru)

        return jsonify(chart_data), 200
    except Exception as e:
        print(e)
        return jsonify({"error": "Gagal mengambil data grafik"}), 500

# 3. SEED DATA (Untuk isi dummy cepat)
@survey_bp.route('/surveys/seed', methods=['POST'])
def seed_data():
    try:
        dummy1 = Survey(nik="631818198718", date=datetime(2025, 10, 1), wilayah="Madiun", kader="Ucup", kalori=540)
        dummy2 = Survey(nik="631818198719", date=datetime(2025, 10, 2), wilayah="Kediri", kader="Budi", kalori=600)
        dummy3 = Survey(nik="631818198720", date=datetime(2025, 10, 3), wilayah="Ponorogo", kader="Sinta", kalori=750)
        
        db.session.add_all([dummy1, dummy2, dummy3])
        db.session.commit()
        return jsonify({"message": "Data dummy berhasil ditambahkan!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500