from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db #
from app.models.chat_ai_model import ChatAI #
from groq import Groq
from app.config import Config #
from app.utils.ai_insight_prompt import build_ai_insight_prompt #

chat_bp = Blueprint("chat_bp", __name__)
client = Groq(api_key=Config.GROQ_API_KEY)

@chat_bp.route("/chat", methods=["POST"])
@jwt_required()
def chat_ai():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400

        message = data.get("message")
        survey_id = data.get("survey_id")
        
        # 1. LOGIKA PENENTUAN PROMPT (ANALISIS GIZI VS CHAT BIASA)
        if "nama_balita" in data:
            # Menggunakan prompt khusus yang menganalisis daftar item & usia
            prompt = build_ai_insight_prompt(
                nama_balita=data.get("nama_balita"),
                usia_bulan=data.get("usia_bulan"),
                berat_badan=data.get("berat_badan"),
                tinggi_badan=data.get("tinggi_badan"),
                total_kalori=data.get("total_kalori"),
                total_protein=data.get("total_protein"),
                status_gizi=data.get("status_gizi"),
                daftar_makanan=data.get("daftar_makanan") # Meneruskan rincian makanan dari Flutter
            )
            log_msg = f"Analisis AI untuk {data.get('nama_balita')} (Menu: {data.get('daftar_makanan')})"
        else:
            prompt = message
            log_msg = message

        if not prompt:
            return jsonify({"error": "Message cannot be empty"}), 400

        # 2. PANGGIL GROQ AI (Model llama-3.1-8b-instant Aktif)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Anda adalah ahli gizi ramah asisten aplikasi GiziLens. Berikan saran medis akurat standar Puskesmas."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
        )

        ai_reply = response.choices[0].message.content

        # 3. SIMPAN RIWAYAT KE DATABASE
        user_chat = ChatAI(user_id=user_id, role="user", message=log_msg, survey_id=survey_id)
        ai_chat = ChatAI(user_id=user_id, role="ai", message=ai_reply, survey_id=survey_id)
        
        db.session.add(user_chat)
        db.session.add(ai_chat)
        db.session.commit()

        return jsonify({"reply": ai_reply}), 200

    except Exception as e:
        print(f"ERROR BACKEND: {str(e)}")
        return jsonify({"error": "AI Service currently unavailable"}), 500