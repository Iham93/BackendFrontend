# run.py
from app import create_app
from flask import Flask

app = create_app()

@app.route('/')
def home():
    return "<h1>Backend GiziLens Berjalan! 🚀</h1>"

if __name__ == "__main__":
    # Host 0.0.0.0 artinya menerima koneksi dari semua perangkat di jaringan yang sama
    app.run(debug=True, host='0.0.0.0', port=5000)