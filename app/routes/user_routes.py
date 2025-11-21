# backend101/app/routes/user_routes.py
from flask import Blueprint, request, jsonify
from sqlalchemy import func
from ..extensions import db 
from ..models.user_model import User
from ..models.survey_model import Survey
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity 

user_bp = Blueprint('user_bp', __name__)

# 1. Endpoint REGISTRASI (POST /api/users)
@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    full_name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')
    nik = data.get('nik')
    phone_number = data.get('phone_number')

    if not all([full_name, email, password]):
        return jsonify({"error": "Nama, Email, dan Password wajib diisi."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email sudah terdaftar."}), 409 

    try:
        new_user = User(
            full_name=full_name, 
            email=email, 
            password=password,
            nik=nik,
            phone_number=phone_number
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"message": "Berhasil daftar!", "user": new_user.to_dict()}), 201 
    except Exception as e:
        db.session.rollback()
        print(e)
        return jsonify({"error": "Server error."}), 500


# 2. Endpoint LOGIN (POST /api/login)
@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({"error": "Email & Password wajib diisi."}), 400

    user = User.query.filter_by(email=email).first()

    if user and user.check_password(password):
        # Buat Access Token JWT
        access_token = create_access_token(identity=str(user.id)) 
        return jsonify({
            "message": "Login Berhasil!",
            "access_token": access_token,
            "full_name": user.full_name, 
            "user_id": user.id
        }), 200
    else:
        return jsonify({"error": "Email atau Password salah."}), 401 


# 3. Endpoint GANTI PASSWORD (PUT /api/change-password)
@user_bp.route('/change-password', methods=['PUT'])
@jwt_required() # Wajib Login
def change_password():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    old_password = data.get('old_password')
    new_password = data.get('new_password')

    if not all([old_password, new_password]):
        return jsonify({"error": "Password lama dan baru wajib diisi."}), 400

    user = User.query.get(current_user_id)

    if not user.check_password(old_password):
        return jsonify({"error": "Kata sandi lama salah."}), 401

    try:
        user.set_password(new_password)
        db.session.commit()
        return jsonify({"message": "Kata sandi berhasil diperbarui!"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Gagal mengganti password."}), 500


# 4. Endpoint DASHBOARD STATS (GET /api/dashboard-stats)
@user_bp.route('/dashboard-stats', methods=['GET'])
def dashboard_stats():
    try:
        total_users = User.query.count() 
        total_data_survei = Survey.query.count()
        
        avg_cal_query = db.session.query(func.avg(Survey.kalori)).scalar()
        avg_calories = int(avg_cal_query) if avg_cal_query else 0

        return jsonify({
            "total_data": str(f"{total_data_survei:,}"), 
            "avg_calories": f"{avg_calories} Kalori",
            "active_cadres": str(total_users)
        }), 200
    except Exception as e:
        return jsonify({"error": "Gagal mengambil data statistik"}), 500


# 5. Endpoint EDIT USER (PUT /api/users/<id>)
@user_bp.route('/users/<int:id>', methods=['PUT'])
@jwt_required() # Butuh login
def update_user(id):
    current_user_id = get_jwt_identity()
    
    # Keamanan: Pastikan user hanya bisa edit akunnya sendiri
    if str(current_user_id) != str(id):
        return jsonify({"error": "Anda tidak berhak mengedit akun ini."}), 403

    user = User.query.get(id)
    if not user:
        return jsonify({"error": "User tidak ditemukan"}), 404

    data = request.get_json()
    
    # Update data jika ada dikirim
    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'email' in data:
        user.email = data['email']
    if 'nik' in data:
        user.nik = data['nik']
    if 'phone_number' in data:
        user.phone_number = data['phone_number']

    try:
        db.session.commit()
        return jsonify({"message": "Data berhasil diperbarui!", "user": user.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Gagal update data"}), 500


# 6. Endpoint HAPUS USER (DELETE /api/users/<id>)
@user_bp.route('/users/<int:id>', methods=['DELETE'])
@jwt_required() # Butuh login
def delete_user(id):
    current_user_id = get_jwt_identity()
    
    # Keamanan: Hanya bisa hapus akun sendiri
    if str(current_user_id) != str(id):
        return jsonify({"error": "Anda tidak berhak menghapus akun ini."}), 403

    user = User.query.get(id)
    if not user:
        return jsonify({"error": "User tidak ditemukan"}), 404

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "Akun berhasil dihapus permanen."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Gagal menghapus akun"}), 500