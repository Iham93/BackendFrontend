import os
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models.survey_model import Survey
from app.utils.gizi_helper import hitung_status_gizi

# PENANGANAN IMPORT MODEL CHAT
try:
    from app.models.chat_model import ChatAI
except ImportError:
    ChatAI = None 

survey_bp = Blueprint("survey", __name__)

# Folder penyimpanan gambar
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# =====================================================
# 1. CREATE SURVEY (MENDUKUNG MULTI-SESI & MULTI-IMAGE)
# =====================================================
@survey_bp.route("/surveys/scan", methods=["POST"])
@jwt_required()
def scan_and_create_survey():
    """
    Menerima data survei dan LIST gambar dari Flutter.
    Mendukung penyimpanan 3 foto sesi makan sekaligus (Pagi, Siang, Sore).
    """
    user_id = get_jwt_identity()
    data = request.form
    
    # Menerima LIST file gambar dengan key 'image' sesuai ApiService di Flutter
    files = request.files.getlist('image') 

    if not data and not files:
        return jsonify({"error": "Data atau file tidak ditemukan"}), 400

    try:
        # Ekstraksi data identitas
        nama_balita = data.get("nama_balita")
        nik = data.get("nik")
        usia_bulan = data.get("usia_bulan")
        waktu_makan = data.get("waktu_makan", "Pagi")
        
        # LOGIKA GROUP_ID: Pengelompokan berdasarkan NIK & Tanggal hari ini
        today_str = date.today().strftime('%Y%m%d')
        group_id = f"GRP-{nik}-{today_str}"

        # PROSES MULTI-IMAGE: Simpan semua foto yang diunggah
        image_paths = []
        for file in files:
            if file:
                filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                file_full_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_full_path)
                image_paths.append(f"uploads/{filename}")

        # Simpan path gambar sebagai string dipisahkan koma (CSV format)
        final_image_path = ",".join(image_paths) if image_paths else None

        # Kalkulasi Status Gizi Otomatis
        total_kalori = data.get("total_kalori", 0)
        total_protein = data.get("total_protein", 0)
        status_gizi_hitung = hitung_status_gizi(
            total_kalori=float(total_kalori) if total_kalori else 0.0,
            usia_bulan=int(usia_bulan) if usia_bulan else 0
        )
        status_final = data.get("status_gizi") or status_gizi_hitung

        # Penentuan tingkat risiko AI
        ai_risk = data.get("ai_risk")
        if not ai_risk:
            low_status = status_final.lower()
            ai_risk = "critical" if any(x in low_status for x in ["critical", "sangat_kurang", "perlu perbaikan"]) else "normal"

        # Buat Objek Survey Baru
        new_survey = Survey(
            user_id=user_id,
            nama_balita=nama_balita,
            nik=nik,
            nomor_wa=data.get("nomor_wa"),
            usia_bulan=usia_bulan,
            berat_badan=data.get("berat_badan"),
            tinggi_badan=data.get("tinggi_badan"),
            wilayah=data.get("wilayah") or data.get("asal_posyandu"),
            kader_nama=data.get("kader_nama") or data.get("nama_kader"),
            waktu_makan=waktu_makan,
            group_id=group_id,
            hasil_deteksi=data.get("hasil_deteksi"),
            total_kalori=total_kalori,
            total_protein=total_protein,
            status_gizi=status_final,
            ai_risk=ai_risk,
            ai_summary=data.get("ai_summary"),
            image_path=final_image_path
        )

        db.session.add(new_survey)
        db.session.commit()

        # CEK KELENGKAPAN: Apakah sudah 3 sesi terkumpul hari ini untuk balita ini
        completed_today = Survey.query.filter_by(group_id=group_id).all()
        is_complete = len(completed_today) >= 3

        return jsonify({
            "status": "success",
            "message": "Data gizi harian berhasil disimpan",
            "is_daily_complete": is_complete,
            "data": new_survey.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"DATABASE ERROR: {str(e)}")
        return jsonify({"error": f"Gagal menyimpan ke database: {str(e)}"}), 500


# =====================================================
# 2. GET ALL SURVEYS (UNTUK DASHBOARD REACT)
# =====================================================
@survey_bp.route("/surveys", methods=["GET"])
@jwt_required()
def get_surveys():
    """
    Mengambil semua daftar survei. 
    Mendukung query param ?all=true untuk melihat data seluruh kader.
    """
    user_id = get_jwt_identity()
    show_all = request.args.get("all") == "true" 

    if show_all:
        surveys = Survey.query.order_by(Survey.created_at.desc()).all()
    else:
        surveys = Survey.query.filter_by(user_id=user_id).order_by(Survey.created_at.desc()).all()

    return jsonify({
        "status": "success",
        "data": [s.to_dict() for s in surveys]
    }), 200


# =====================================================
# 3. GET DETAIL SURVEY (TERMASUK RIWAYAT HARIAN)
# =====================================================
@survey_bp.route("/surveys/<int:survey_id>", methods=["GET"])
@jwt_required()
def get_survey_detail(survey_id):
    """
    Mengambil detail satu survei beserta sesi makan lain di hari yang sama.
    Digunakan untuk menyusun tabel PDF 3 sesi makan.
    """
    survey = Survey.query.get(survey_id)
    if not survey:
        return jsonify({"status": "error", "message": "Data tidak ditemukan"}), 404

    survey_data = survey.to_dict()
    
    # Ambil sesi lain (Pagi/Siang/Sore) yang memiliki group_id sama
    daily_history = Survey.query.filter(
        Survey.group_id == survey.group_id,
        Survey.id != survey.id
    ).all()
    
    survey_data['daily_history'] = [s.to_dict() for s in daily_history]

    # Sinkronisasi saran AI terakhir dari tabel Chat jika summary kosong
    if ChatAI:
        last_chat = ChatAI.query.filter_by(survey_id=survey_id, role='ai').order_by(ChatAI.created_at.desc()).first()
        if last_chat:
            survey_data['ai_summary'] = last_chat.message
    
    return jsonify({
        "status": "success",
        "data": survey_data
    }), 200


# =====================================================
# 4. UPDATE SURVEY (EDIT DATA)
# =====================================================
@survey_bp.route("/surveys/<int:survey_id>", methods=["PUT"])
@jwt_required()
def update_survey(survey_id):
    """
    Memperbarui identitas atau ringkasan data survei yang sudah ada.
    """
    data = request.get_json()
    survey = Survey.query.get(survey_id)

    if not survey:
        return jsonify({"status": "error", "message": "Data tidak ditemukan"}), 404

    try:
        if 'nama_balita' in data: survey.nama_balita = data['nama_balita']
        if 'nik' in data: survey.nik = data['nik']
        if 'ai_summary' in data: survey.ai_summary = data['ai_summary']
        if 'waktu_makan' in data: survey.waktu_makan = data['waktu_makan']
        if 'wilayah' in data: survey.wilayah = data['wilayah']
        
        db.session.commit()
        return jsonify({
            "status": "success", 
            "message": "Data berhasil diperbarui", 
            "data": survey.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500


# =====================================================
# 5. FILTER SURVEY (BERDASARKAN WILAYAH & BULAN)
# =====================================================
@survey_bp.route("/surveys/filter", methods=["GET"])
@jwt_required()
def filter_surveys():
    """
    Mencari data berdasarkan wilayah posyandu atau filter bulan tertentu.
    """
    user_id = get_jwt_identity()
    wilayah = request.args.get("wilayah")
    month = request.args.get("month") # format: YYYY-MM

    query = Survey.query.filter_by(user_id=user_id)
    
    if wilayah and wilayah != "Semua Wilayah": 
        query = query.filter(Survey.wilayah == wilayah)

    if month:
        try:
            target_date = datetime.strptime(month, "%Y-%m")
            query = query.filter(
                db.extract('month', Survey.created_at) == target_date.month,
                db.extract('year', Survey.created_at) == target_date.year
            )
        except ValueError:
            return jsonify({"error": "Format bulan salah, gunakan YYYY-MM"}), 400

    surveys = query.order_by(Survey.created_at.desc()).all()
    return jsonify({
        "status": "success", 
        "data": [s.to_dict() for s in surveys]
    }), 200