import os
import uuid
from flask import Blueprint, request, jsonify
from ultralytics import YOLO

food_bp = Blueprint("food_bp", __name__)

# Menggunakan path dinamis agar model terbaca dengan benar
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "yolo", "best.pt")

# Memuat model YOLO
try:
    model = YOLO(MODEL_PATH)
except Exception as e:
    print(f"Error loading model: {e}")

# Folder penyimpanan gambar sementara (Windows Friendly)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "..", "uploads")
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@food_bp.route("/detect-food", methods=["POST"])
def detect_food():
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400

    file = request.files["file"]
    
    # Generate nama file unik agar tidak bentrok
    filename = f"{uuid.uuid4().hex}.jpg"
    temp_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(temp_path)

    try:
        # Proses prediksi dengan YOLO
        results = model.predict(source=temp_path, conf=0.25, save=False)

        detections = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                detections.append({
                    "label": model.names[cls_id],
                    "confidence": float(box.conf[0])
                })

        # Hapus gambar setelah diproses untuk menghemat storage
        if os.path.exists(temp_path):
            os.remove(temp_path)

        return jsonify({
            "status": "success",
            "detections": detections
        })
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({"status": "error", "message": str(e)}), 500