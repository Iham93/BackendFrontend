def hitung_status_gizi(total_kalori, usia_bulan):
    """
    Menentukan status gizi balita berdasarkan
    total kalori & usia (bulan)
    """

    # Estimasi AKG Balita
    if usia_bulan <= 36:
        akg = 1000
    else:
        akg = 1200

    persentase = (total_kalori / akg) * 100

    if persentase < 70:
        return "kurang"
    elif persentase <= 120:
        return "cukup"
    else:
        return "berlebih"
