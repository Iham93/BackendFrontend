from flask import Blueprint, request, jsonify
from sqlalchemy import func
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from app.extensions import db
from app.models.user_model import User
from app.models.survey_model import Survey

user_bp = Blueprint("user_bp", __name__)

# =====================================================
# 1. REGISTER USER (KADER / MITRA)
# =====================================================
@user_bp.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()

    if not all([
        data.get("full_name"),
        data.get("email"),
        data.get("password")
    ]):
        return jsonify({"error": "Nama, Email, Password wajib diisi"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email sudah terdaftar"}), 409

    try:
        user = User(
            full_name=data["full_name"],
            email=data["email"],
            nik=data.get("nik"),
            phone_number=data.get("phone_number"),
            wilayah=data.get("wilayah"),
            role=data.get("role", "kader")  # Default role adalah kader
        )
        user.set_password(data["password"])

        db.session.add(user)
        db.session.commit()

        return jsonify({
            "message": "Registrasi berhasil",
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "role": user.role
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# =====================================================
# 2. LOGIN (JWT + ROLE)
# =====================================================
@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email dan password wajib diisi"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Email atau password salah"}), 401

    # Generate token akses berdasarkan ID User
    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "access_token": access_token,
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "role": user.role,
            "nik": user.nik,
            "email": user.email
        }
    }), 200


# =====================================================
# 3. ADMIN: GET ALL USERS (KHUSUS MITRA)
# =====================================================
@user_bp.route('/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    current_user_id = get_jwt_identity()
    admin = User.query.get(current_user_id)
    
    # Validasi Keamanan: Pastikan hanya role 'mitra' yang bisa melihat semua user
    if not admin or admin.role != 'mitra':
        return jsonify({"error": "Akses ditolak. Hanya Mitra yang dapat mengakses data ini."}), 403

    users = User.query.all()
    users_data = [{
        "id": u.id,
        "full_name": u.full_name,
        "email": u.email,
        "phone_number": u.phone_number,
        "role": u.role,
        "wilayah": u.wilayah
    } for u in users]

    return jsonify({
        "status": "success",
        "data": users_data
    }), 200


# =====================================================
# 4. ADMIN: RESET PASSWORD KADER (KHUSUS MITRA)
# =====================================================
@user_bp.route('/admin/users/<int:user_id>/reset-password', methods=['PUT'])
@jwt_required()
def admin_reset_password(user_id):
    current_user_id = get_jwt_identity()
    admin = User.query.get(current_user_id)
    
    # Hanya Mitra yang boleh ganti password orang lain
    if not admin or admin.role != 'mitra':
        return jsonify({"error": "Akses ditolak"}), 403

    data = request.get_json()
    new_password = data.get("new_password")

    if not new_password:
        return jsonify({"error": "Password baru wajib diisi"}), 400

    target_user = User.query.get(user_id)
    if not target_user:
        return jsonify({"error": "User tidak ditemukan"}), 404

    # Eksekusi ganti password tanpa perlu password lama
    target_user.set_password(new_password)
    db.session.commit()

    return jsonify({"message": f"Password untuk {target_user.full_name} berhasil direset"}), 200


# =====================================================
# 5. ADMIN: LOG AKTIVITAS KADER (KHUSUS MITRA)
# =====================================================
@user_bp.route('/admin/users/<int:user_id>/activity', methods=['GET'])
@jwt_required()
def get_kader_activity(user_id):
    current_user_id = get_jwt_identity()
    admin = User.query.get(current_user_id)
    
    if not admin or admin.role != 'mitra':
        return jsonify({"error": "Akses ditolak"}), 403

    # Mencari survey berdasarkan user_id (kader yang menginput)
    activities = Survey.query.filter_by(user_id=user_id).order_by(Survey.created_at.desc()).all()
    
    return jsonify({
        "status": "success",
        "data": [{
            "id": a.id,
            "nama_balita": a.nama_balita,
            "status_gizi": a.status_gizi,
            "wilayah": a.wilayah,
            "tanggal_input": a.created_at.isoformat()
        } for a in activities]
    }), 200


# =====================================================
# 6. DASHBOARD STATS (KHUSUS MITRA)
# =====================================================
@user_bp.route("/dashboard-stats", methods=["GET"])
@jwt_required()
def dashboard_stats():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != "mitra":
        return jsonify({"error": "Akses ditolak"}), 403

    total_data = Survey.query.count()
    avg_cal = db.session.query(func.avg(Survey.total_kalori)).scalar() or 0
    active_cadres = User.query.filter_by(role="kader").count()

    return jsonify({
        "total_data": total_data,
        "avg_calories": int(avg_cal) if avg_cal else 0,
        "active_cadres": active_cadres
    }), 200


# =====================================================
# 7. AUTH ME (GET PROFILE DATA USER LOGIN)
# =====================================================
@user_bp.route("/auth/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "User tidak ditemukan"}), 404
        
    return jsonify({
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "wilayah": user.wilayah,
        "phone_number": user.phone_number
    }), 200


# =====================================================
# 8. UPDATE SURVEY (FITUR EDIT OLEH KADER)
# =====================================================
@user_bp.route('/surveys/<int:id>', methods=['PUT'])
@jwt_required()
def update_survey(id):
    """
    Endpoint untuk mengedit data survei yang sudah tersimpan.
    Hanya bisa diakses oleh user yang sudah login.
    """
    survey = Survey.query.get_or_404(id)
    data = request.get_json()
    
    # Update field yang diizinkan untuk diedit
    survey.nama_balita = data.get('nama_balita', survey.nama_balita)
    survey.usia_bulan = data.get('usia_bulan', survey.usia_bulan)
    survey.berat_badan = data.get('berat_badan', survey.berat_badan)
    survey.tinggi_badan = data.get('tinggi_badan', survey.tinggi_badan)
    survey.hasil_deteksi = data.get('hasil_deteksi', survey.hasil_deteksi)
    survey.ai_summary = data.get('ai_summary', survey.ai_summary)
    
    try:
        db.session.commit()
        return jsonify({"message": "Data berhasil diperbarui"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500