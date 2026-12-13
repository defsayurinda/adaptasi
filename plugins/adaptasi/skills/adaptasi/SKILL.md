---
name: adaptasi
description: Mesin adaptasi yang membuat kerja AI makin bagus tiap kali dipakai - menyaring koreksi, pujian, dan aturan pengguna menjadi pelajaran berskor, menerapkan pelajaran sebelum bekerja, memeriksa diri sebelum menyerahkan, membuang yang gagal, dan mempromosikan yang terbukti ke aturan tetap. Pakai saat pengguna mengetik /adaptasi, "refleksi", "evaluasi cara kerja", "catat pelajaran", "ingat ini", "mulai sekarang selalu...", "jangan ulangi", "kenapa salah lagi", "rapikan pelajaran", "ekspor profil", saat hook Adaptasi melaporkan kotak masuk penuh, dan di akhir tugas besar (retro singkat), walau nama skill tidak disebut.
---

# Adaptasi

Tujuan: **setiap tugas lebih baik dari tugas sebelumnya**, tanpa pengguna mengulang koreksi yang sama.
Balas dalam bahasa pengguna. Data pribadi ada di folder data (`ADAPTASI_HOME`, atau `~/.adaptasi`), bukan di repo ini.

```
 kerja ──► TANGKAP (hook Stop) ──► kotak masuk ──► SARING (/adaptasi) ──► buku pelajaran
   ▲                                                                       │
   └──── INGAT (hook SessionStart) ◄── PERIKSA DIRI ◄── PROMOSI / PENSIUN ◄─┘
```

Skrip ada di folder `scripts/` di samping berkas ini. Jalankan dengan
`python <skrip>`. Semua skrip hanya pustaka standar.

## 1. Selama bekerja (otomatis, tanpa diminta)

1. **Sebelum mulai**: pelajaran domain ini sudah disuntikkan hook awal sesi (blok `[Adaptasi]`). Bila tidak ada dan
   tugasnya besar, jalankan `pelajaran.py daftar --domain <domain> --status aktif`.
2. **Sebelum menyerahkan hasil**: periksa diri dengan pelajaran yang relevan + daftar cek modul domain
   (`modul/<domain>.md`). Perbaiki sendiri yang melanggar; baru serahkan.
3. Bila sebuah pelajaran menentukan keputusan, sebut ID-nya satu kali (mis. "pakai P-0012"), lalu
   `pelajaran.py pakai P-0012` di akhir tugas. Pelajaran yang tidak pernah dipakai akan tidur sendiri.
4. Bila pengguna mengoreksi hal yang **sudah ada** di buku → itu kegagalan penerapan: perbaiki, lalu
   `pelajaran.py naik <id> --bukti "dikoreksi lagi: ..."` dan pertimbangkan memindahkannya ke aturan tetap (§3).
5. Bila pengguna mengucapkan aturan baru ("mulai sekarang…", "jangan pernah…"), catat langsung:
   `pelajaran.py tambah --domain <d> --jenis aturan --aturan "..." --bukti "diminta <tanggal>"`, sebut satu baris.

## 2. Saring kotak masuk (`/adaptasi`, atau saat hook menyarankan)

1. `python status.py` → lihat jumlah sinyal, domain, calon promosi.
2. Baca `inbox.jsonl` di folder data (sinyal: `aturan` / `koreksi` / `pujian`, sudah disamarkan). Banyak yang bukan
   pelajaran (mis. "kurang" dalam kalimat biasa): buang tanpa ragu.
3. Untuk tiap sinyal yang bermakna, tentukan:
   | Temuan | Tindakan |
   |---|---|
   | koreksi yang bisa digeneralisasi ("tabel tanpa garis vertikal", "angka harus ada sumber") | `tambah` jenis `aturan`/`anti-pola` |
   | pujian atas cara tertentu (hasil disetujui, "mirip", "pas") | `tambah` jenis `pola`, atau `naik` bila sudah ada |
   | selera pribadi (gaya bahasa, panjang jawaban) | `tambah` jenis `selera` domain `umum` |
   | koreksi atas pelajaran yang ada (pelajaran itu salah) | `turun <id>` + `ubah` bunyinya, atau biarkan pensiun |
   | kejadian sekali, tidak bisa digeneralisasi | buang |
4. Tulis aturan **satu kalimat, perintah, dapat diperiksa** ("Setiap angka di laporan diberi sumber pasal/halaman"),
   bukan cerita. Satu pelajaran = satu hal. Gabungkan duplikat (`naik` yang lama, jangan `tambah` baru).
5. Pelajaran dari satu sinyal saja: status `calon` (tidak disuntikkan). Naik ke `aktif` saat terbukti lagi.
6. Tunjukkan ringkasan dalam **satu tabel** (ID, domain, aturan, tindakan) sebelum menulis bila ada `turun`,
   `ubah`, atau pensiun; `tambah`/`naik` boleh langsung (mudah dibalik).
7. `pelajaran.py selesai-inbox`, lalu `rapikan.py` (uji kering) dan tampilkan usulannya.

## 3. Promosi dan pensiun (perlu persetujuan pengguna)

- **Promosi**: pelajaran `aktif` dengan skor ≥ `promote_at_score` (bawaan 3) adalah aturan yang terbukti. Usulkan
  memindahkannya ke berkas aturan tetap domain itu (`promote_targets` di `config.json`: CLAUDE.md proyek, SKILL.md,
  panduan). Tampilkan baris yang akan ditambah + berkas tujuan; setelah "setuju": sunting berkas itu (satu aturan
  satu rumah: bila aturan serupa sudah ada di sana, perbarui, jangan menggandakan), lalu `pelajaran.py promosi <id> --ke <berkas>`.
- **Pensiun**: `rapikan.py --terapkan` setelah pengguna setuju dengan daftar uji keringnya. Yang pensiun pindah ke
  `lessons-archive.md` (tidak dihapus, bisa dihidupkan lagi dengan `ubah --status aktif`).
- Aturan yang **dicabut pengguna** ("itu sudah tidak berlaku") langsung `ubah --status pensiun`, dan hapus juga dari
  berkas promosi bila pernah dipromosikan.

## 4. Retro akhir tugas besar (≤ 5 baris, otomatis)

Setelah tahap/karya/laporan selesai, tulis ke pengguna:
1. Yang berhasil (→ `naik`/`tambah pola`), 2. yang diulang/dikoreksi (→ `tambah anti-pola`),
3. satu hal yang dicoba beda lain kali. Catat lewat `pelajaran.py`; jangan minta izin untuk ini.

## 5. Ekspor ke AI lain

`python ekspor.py [--domain d]` → `<data>/ekspor/` berisi `agents.md`, `claude-proyek.md`, `chatgpt.md`,
`gemini-gem.md` dalam batas karakter tiap layanan. Sebut ke pengguna berkas mana ditempel ke mana. Batas karakter
layanan berubah; cek di web bila ragu dan sebut tanggalnya.

## 6. Mulai dari nol (pengguna baru)

1. Buat folder data (atau repo privat) dan `config.json` dari `contoh/config.json` di repo: peta `domains`
   (domain → potongan nama folder) dan `promote_targets`.
2. Isi `profil.md` (siapa pengguna, gaya jawaban, aturan keras) ≤ 60 baris.
3. Benih: tanyakan 5 koreksi yang paling sering diulang pengguna ke AI; jadikan pelajaran `aktif` skor 1.
4. Arahkan hook: `ADAPTASI_HOME` atau `~/.adaptasi/config.json` → `{"data": "<folder data>"}`.

## Aturan keras

- **Jangan mengarang pelajaran.** Setiap pelajaran punya bukti (tanggal + kejadian). Tanpa bukti → jangan ditulis.
- Data pribadi (nama orang, nomor, NIK/NIM, kunci API, data proyek nyata) tidak masuk ke bunyi aturan; tulis jenisnya.
- Buku pelajaran kecil: ≤ ±30 pelajaran `aktif` per domain. Lebih dari itu → gabungkan atau promosikan.
- Pelajaran tidak boleh bertentangan dengan perintah pengguna saat ini; perintah saat ini menang, lalu tanya apakah
  pelajarannya perlu diubah.
- Modul domain (`modul/*.md`) adalah titik awal umum; pelajaran pengguna sendiri selalu menang.

## Modul domain

| Modul | Untuk |
|---|---|
| `modul/akademik.md` | laporan, skripsi, tugas besar, presentasi, lomba |
| `modul/teknik.md` | hitungan, Excel/skrip, gambar teknik, model, verifikasi |
| `modul/lapangan.md` | pendampingan, laporan berkala, koordinasi, pesan ke pihak lain |
| `modul/kode.md` | repo, situs, aplikasi, uji, rilis |
| `modul/konten.md` | video pendek, channel, algoritma, ATM vs ide original |
| `modul/sesi.md` | buka/tutup sesi, serah terima, pindah akun, hemat kuota |
