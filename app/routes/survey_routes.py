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
        surveys = Survey.query.order_by(Survey.date.desc()).all()
        output = [s.to_dict() for s in surveys]
        return jsonify(output), 200
    except Exception as e:
        print(e)
        return jsonify({"error": "Gagal mengambil data survei"}), 500

# 2. DATA CHART (Endpoint untuk Grafik)
@survey_bp.route('/surveys/chart-data', methods=['GET'])
def get_chart_data():
    try:
        # Ambil rata-rata kalori per hari, limit 7 hari terakhir
        results = db.session.query(
            Survey.date, 
            func.avg(Survey.kalori)
        ).group_by(Survey.date).order_by(Survey.date.desc()).limit(7).all()

        # Format data: Label (Tanggal/Bulan) & Value (Kalori)
        chart_data = [
            {
                "label": r[0].strftime('%d/%m'), 
                "value": int(r[1])               
            } 
            for r in results
        ][::-1] # Balik urutan agar dari tanggal lama ke baru (Kiri ke Kanan)

        return jsonify(chart_data), 200
    except Exception as e:
        print(e)
        return jsonify({"error": "Gagal mengambil data grafik"}), 500

# 3. SEED DATA (Isi Database dengan Data Dummy 7 Hari)
@survey_bp.route('/surveys/seed', methods=['POST'])
def seed_data():
    try:
        # Data Dummy 7 Hari (19 Nov - 25 Nov 2025)
        dummy_list = [
            {"nik": "DUMMY01", "date": datetime(2025, 11, 19), "wilayah": "Madiun", "kader": "Siti", "kalori": 350},
            {"nik": "DUMMY02", "date": datetime(2025, 11, 20), "wilayah": "Madiun", "kader": "Siti", "kalori": 450},
            {"nik": "DUMMY03", "date": datetime(2025, 11, 21), "wilayah": "Ponorogo", "kader": "Budi", "kalori": 400},
            {"nik": "DUMMY04", "date": datetime(2025, 11, 22), "wilayah": "Madiun", "kader": "Siti", "kalori": 500},
            {"nik": "DUMMY05", "date": datetime(2025, 11, 23), "wilayah": "Ngawi", "kader": "Rina", "kalori": 480},
            {"nik": "DUMMY06", "date": datetime(2025, 11, 24), "wilayah": "Madiun", "kader": "Siti", "kalori": 550},
            {"nik": "DUMMY07", "date": datetime(2025, 11, 25), "wilayah": "Magetan", "kader": "Joko", "kalori": 530},
        ]
        
        added_count = 0
        for data in dummy_list:
            # Cek apakah data tanggal & nik ini sudah ada? (Biar gak dobel kalau di-klik berkali-kali)
            exists = Survey.query.filter_by(date=data["date"], nik=data["nik"]).first()
            if not exists:
                new_survey = Survey(
                    nik=data["nik"],
                    date=data["date"],
                    wilayah=data["wilayah"],
                    kader=data["kader"],
                    kalori=data["kalori"],
                    image="/assets/makanan_dummy.jpg"
                )
                db.session.add(new_survey)
                added_count += 1
        
        db.session.commit()
        
        if added_count > 0:
            return jsonify({"message": f"Berhasil menambahkan {added_count} data dummy ke database!"}), 201
        else:
            return jsonify({"message": "Data dummy sudah ada, tidak ada yang ditambahkan."}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500