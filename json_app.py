import json
from datetime import datetime

mahasiswa = {
    "nim": "12345678",
    "nama": "Contoh Mahasiswa",
    "program_studi": "Teknik Informatika",
    "angkatan": 2023,
    "aktif": True,
    "generated_at": datetime.now().isoformat()
}

# ensure_ascii=False agar karakter non-ASCII (Indonesia) tetap terbaca
print(json.dumps(mahasiswa, ensure_ascii=False, indent=2))