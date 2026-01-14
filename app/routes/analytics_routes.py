from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.models.survey_model import Survey
from app.extensions import db
from sqlalchemy import func

analytics_bp = Blueprint("analytics", __name__)

# =====================================================
# 1. SUMMARY STATISTICS (KARTU STATISTIK DASHBOARD)
# =====================================================
@analytics_bp.route("/analytics/summary", methods=["GET"])
@jwt_required()
def get_analytics_summary():
    """
    Mengambil ringkasan data total survei, status risiko, 
    dan distribusi wilayah untuk filter di React Dashboard.
    """
    try:
        # Menghitung statistik berdasarkan kolom ai_risk
        total = Survey.query.count()
        critical = Survey.query.filter_by(ai_risk="critical").count()
        warning = Survey.query.filter_by(ai_risk="warning").count()
        normal = Survey.query.filter_by(ai_risk="normal").count()
        
        # Mengambil data per Wilayah untuk dropdown filter di React
        wilayah_stats = db.session.query(
            Survey.wilayah, func.count(Survey.id)
        ).group_by(Survey.wilayah).all()

        return jsonify({
            "status": "success",
            "data": {
                "total_survei": total,
                "critical": critical,
                "warning": warning,
                "normal": normal,
                "wilayah_distribusi": dict(wilayah_stats)
            }
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# =====================================================
# 2. RISK TREND PER WILAYAH / BULAN (GRAFIK TREND)
# =====================================================
@analytics_bp.route("/analytics/risk-trend", methods=["GET"])
@jwt_required()
def risk_trend():
    """
    Mengambil data tren bulanan risiko gizi (normal/warning/critical).
    Mendukung filter berdasarkan parameter query 'wilayah'.
    """
    wilayah = request.args.get("wilayah")

    # Query untuk mengelompokkan data berdasarkan bulan dan tingkat risiko
    query = (
        db.session.query(
            func.date_format(Survey.created_at, "%Y-%m").label("month"),
            Survey.ai_risk,
            func.count(Survey.id)
        )
        .group_by("month", Survey.ai_risk)
        .order_by("month")
    )

    # Menambahkan filter wilayah jika parameter tersedia
    if wilayah:
        query = query.filter(Survey.wilayah == wilayah)

    rows = query.all()

    # Strukturisasi data agar mudah dikonsumsi oleh Recharts/Chart.js di React
    result = {}
    for month, risk, count in rows:
        if month not in result:
            result[month] = {
                "month": month,
                "normal": 0,
                "warning": 0,
                "critical": 0,
            }
        
        # Validasi field risk untuk menghindari KeyError jika ada data null
        if risk in result[month]:
            result[month][risk] += count

    return jsonify({
        "status": "success",
        "data": list(result.values())
    }), 200