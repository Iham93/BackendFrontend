from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.email_service import send_pdf_email
import base64

report_bp = Blueprint("report", __name__)

@report_bp.route("/reports/send-pdf", methods=["POST"])
@jwt_required()
def send_pdf():
    data = request.get_json()

    email = data.get("email")
    pdf_base64 = data.get("pdf")
    filename = data.get("filename", "laporan.pdf")

    if not email or not pdf_base64:
        return jsonify({"error": "Data tidak lengkap"}), 400

    pdf_bytes = base64.b64decode(pdf_base64)

    send_pdf_email(
        to_email=email,
        subject="Laporan Gizi Balita - GiziLens",
        body="Terlampir laporan hasil analisis gizi balita.",
        pdf_bytes=pdf_bytes,
        filename=filename
    )

    return jsonify({"status": "success"}), 200
