# app_survei.py

from flask import Flask, render_template, jsonify

app = Flask(__name__)

# Array Data Survei (BACKEND: Array Data)
ALL_SURVEI_DATA = [
    { 'nik': '631818198718', 'date': '1/10/2025', 'wilayah': 'Madiun', 'kader': 'Ucup', 'kalori': '540 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198719', 'date': '2/10/2025', 'wilayah': 'Kediri', 'kader': 'Budi', 'kalori': '600 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198720', 'date': '3/10/2025', 'wilayah': 'Ponorogo', 'kader': 'Sinta', 'kalori': '720 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198721', 'date': '4/10/2025', 'wilayah': 'Pacitan', 'kader': 'Joko', 'kalori': '410 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198722', 'date': '5/10/2025', 'wilayah': 'Ngawi', 'kader': 'Rifkyy', 'kalori': '850 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198723', 'date': '6/10/2025', 'wilayah': 'Trenggalek', 'kader': 'Dani', 'kalori': '580 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198724', 'date': '7/10/2025', 'wilayah': 'Madiun', 'kader': 'Budi', 'kalori': '490 kkal', 'image': '/assets/makanan_dummy.jpg' },
    { 'nik': '631818198725', 'date': '8/10/2025', 'wilayah': 'Ngawi', 'kader': 'Ucup', 'kalori': '650 kkal', 'image': '/assets/makanan_dummy.jpg' },
]

@app.route('/')
def data_survei_html():
    """BACKEND: Connection ke FE, Cek data dan kirim ke FE."""
    title = 'Data Survei Gizi'
    return render_template('data_survei.html', data=ALL_SURVEI_DATA, title=title)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)