def build_gizi_prompt(
    nama_balita,
    usia_bulan,
    berat_badan,
    tinggi_badan,
    status_gizi,
    makanan_list
):
    makanan_str = ", ".join(makanan_list)

    prompt = f"""
Anda adalah Asisten Gizi Balita.

Data balita:
- Nama: {nama_balita}
- Usia: {usia_bulan} bulan
- Berat badan: {berat_badan} kg
- Tinggi badan: {tinggi_badan} cm
- Status gizi: {status_gizi}

Makanan yang terdeteksi:
{makanan_str}

Tugas:
1. Berikan rekomendasi makanan sederhana untuk balita
2. Gunakan bahasa singkat, ramah, dan mudah dipahami kader
3. Hindari istilah medis berat
4. Maksimal 4 kalimat

Jawaban:
"""
    return prompt
