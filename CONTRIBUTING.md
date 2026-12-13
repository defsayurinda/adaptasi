# Kontribusi

1. Fork, buat cabang `fitur/<nama>`, kirim PR.
2. Skrip hanya memakai pustaka standar Python 3.10+; hook harus gagal diam-diam dan selesai < 1 detik.
3. Tambah atau ubah uji di `tests/`; `python -m pytest -q tests` harus lolos.
4. Modul domain baru: `plugins/adaptasi/skills/adaptasi/modul/<domain>.md` dengan tiga bagian: pola yang terbukti,
   anti-pola yang pernah terjadi, dan daftar cek. Tulis hanya yang benar-benar pernah terjadi, tanpa data pribadi.
5. Pola sinyal baru (bahasa lain) di `_SIG` pada `adaptasi_lib.py`, disertai uji kenari (kalimat netral yang tidak boleh terdeteksi).
