# Modul Kode: repo, situs, aplikasi, uji, rilis

## Pola yang terbukti

1. **Cabang per tahap** (`fitur/...`), PR, tidak push langsung ke `main`; setelah merge `git pull --ff-only`.
2. **Uji hanya berkas yang disentuh** selama bekerja; seluruh uji sekali di akhir, di latar.
3. **Verifikasi bernama per modul** (`tests/verifikasi_*.py`) + uji tata letak di lebar ponsel dan desktop.
4. **CHANGELOG** (Keep a Changelog + SemVer) dan versi cache/aset dinaikkan saat rilis.
5. **Bukti selesai** = keluaran perintah + tangkapan layar, bukan kata "sudah".
6. **Pindai privasi** sebelum push ke repo publik.
7. **Subagen dengan brief tajam**: berkas + fungsi yang ditiru, angka masukan, daftar keluaran, laporan ≤ 30 baris,
   satu lapis (subagen tidak membuka subagen).

## Anti-pola (pernah terjadi)

- Seluruh rangkaian uji dijalankan berulang tiap langkah kecil → menit dan token terbuang.
- Subagen membaca ulang berkas besar dari nol → sebut fungsi yang dipanggil, larang membaca seluruh skrip.
- Worktree + junction menghapus isi folder utama → di folder utama dengan cabang, tanpa junction.
- Folder kerja tertinggal belasan commit setelah merge → `pull --ff-only` wajib.
- Aturan yang sama ditulis di 2–4 tempat lalu bertabrakan → satu aturan, satu rumah; tempat lain menunjuk.
- Kode yang harus jalan di lingkungan terbatas (mis. WebAssembly 32-bit) diuji hanya di desktop.

## Daftar cek sebelum PR

- [ ] Uji berkas yang disentuh lolos; seluruh uji sekali.
- [ ] Tidak ada rahasia/data pribadi di diff (pindai privasi).
- [ ] CHANGELOG/versi diperbarui bila perilaku berubah.
- [ ] Pesan commit/PR dalam bahasa yang disepakati, menyebut alasan.
