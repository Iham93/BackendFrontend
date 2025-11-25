# backend101/run.py
from app import create_app

app = create_app()

# TAMBAHAN: Agar localhost:5000 tidak 404 Not Found
@app.route('/')
def home():
    return "<h1>Backend GiziLens Berjalan! 🚀</h1><p>Silakan akses Frontend di port 3000.</p>"

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')