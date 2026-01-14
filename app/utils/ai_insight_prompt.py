def build_ai_insight_prompt(
    nama_balita,
    usia_bulan,
    berat_badan,
    tinggi_badan,
    total_kalori,
    total_protein,
    status_gizi,
    daftar_makanan, # Parameter baru untuk rincian item
):
    return f"""
Anda adalah Ahli Gizi Posyandu asisten GiziLens. Tugas Anda: Analisis kelayakan menu MPASI/Makanan Balita.

DATA PASIEN:
- Nama: {nama_balita}
- Usia: {usia_bulan} bulan
- Berat/Tinggi: {berat_badan}kg / {tinggi_badan}cm
- Menu Makan: {daftar_makanan}
- Nutrisi Terdeteksi: {total_kalori} kkal, {total_protein}g protein
- Status Gizi Awal: {status_gizi}

TUGAS ANALISIS (Referensi Kemenkes/Puskesmas):
1. Evaluasi apakah "{daftar_makanan}" sudah sesuai tekstur & gizi untuk usia {usia_bulan} bulan (misal: 6-9 bln butuh bubur lumat, 12 bln+ makanan keluarga).
2. Berikan rincian kenapa menu tersebut layak atau kurang (misal: kurang protein hewani, atau tekstur terlalu keras).
3. Berikan saran konkret untuk Kader Posyandu dalam 2-3 kalimat.

JAWABAN WAJIB JSON:
{{
  "risk": "normal|warning|critical",
  "summary": "Analisis detail tentang kecocokan {daftar_makanan} untuk anak {usia_bulan} bulan.",
  "advice": "Saran perbaikan menu atau tindakan kader."
}}
"""