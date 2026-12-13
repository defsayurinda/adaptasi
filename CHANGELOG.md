# Catatan versi

Format: [Keep a Changelog](https://keepachangelog.com/id/1.1.0/), versi [SemVer](https://semver.org/lang/id/).

## [0.1.0] - 2026-12-13
### Ditambah
- Hook `Stop` (`tangkap.py`): menangkap sinyal aturan/koreksi/pujian dari pesan pengguna, inkremental per sesi, disamarkan.
- Hook `SessionStart` (`ingat.py`): memasang pelajaran terbaik per domain folder + pengingat saring kotak masuk.
- Skill `/adaptasi`: saring, skor, periksa diri, retro, promosi, pensiun, ekspor.
- `pelajaran.py`, `rapikan.py`, `status.py`, `ekspor.py`, pemasang `pasang.py` (idempoten, bisa dilepas).
- Modul domain: akademik, teknik, lapangan, kode, konten, sesi.
