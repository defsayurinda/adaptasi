# Modul Sesi: buka/tutup sesi, serah terima, pindah akun, hemat kuota

## Pola yang terbukti

1. **Berkas proyek baku**: CLAUDE.md pendek (fakta proyek saja), `PROGRES.md` pendek (≤ ±80 baris, ditimpa tiap
   tutup sesi), `LOG KERJA.md` (riwayat, tidak dibaca utuh), `KEPUTUSAN.md` (K-nnn, tidak dihapus, yang batal ditandai),
   `VERIFIKASI.md`, `SERAH TERIMA.md`.
2. **Serah terima** saat kuota hampir habis atau pindah akun: posisi, langkah berikutnya persis (berkas + nomor),
   commit WIP + push cabang kerja, prompt lanjut siap tempel. Sesi berikut membacanya dulu.
3. **Mode kerja per proyek**: Belajar (pengguna mencoba dulu, AI memberi petunjuk bertingkat) atau Delegasi
   (AI mengerjakan sampai selesai, pengguna menelaah). Berhenti hanya untuk keputusan milik pengguna.
4. **Model sesuai pekerjaan**: model besar merancang/memutuskan/memeriksa; model menengah melaksanakan; model kecil
   merapikan/membaca. Satu sesi per tahap atau paket kerja supaya konteks kecil.
5. **Baca sempit**: grep, potongan berkas, ekor log; jangan menempel dokumen panjang ke konteks.
6. **Keputusan tanpa hitung ulang**: pilihan yang mengubah angka disiapkan sebagai varian di draf.

## Anti-pola (pernah terjadi)

- `PROGRES` yang hanya ditambah membengkak ratusan KB dan bagian "posisi sekarang" usang.
- Prompt serah terima tersebar di banyak berkas dan format → satu templat, satu tempat.
- Memori akun AI terkunci per folder/akun → yang penting dicatat di berkas proyek (bisa dibaca akun mana pun).
- Log observasi diisi terus tapi tidak pernah ditinjau → tiap catatan harus punya jalur ke tindakan (inilah gunanya
  `/adaptasi`: saring, skor, promosi, pensiun).

## Daftar cek tutup sesi

- [ ] PROGRES ditimpa: selesai apa, posisi, langkah berikutnya persis.
- [ ] Keputusan baru masuk KEPUTUSAN; pelajaran baru masuk buku pelajaran (`pelajaran.py`).
- [ ] Semua perubahan di-commit di cabang kerja.
