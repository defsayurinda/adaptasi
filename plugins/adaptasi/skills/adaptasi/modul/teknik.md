# Modul Teknik: hitungan, Excel/skrip, gambar, model

Titik awal umum dari pengalaman nyata pekerjaan teknik (hitungan desain, tugas besar, lomba, portofolio).
Pelajaran pengguna sendiri di buku pelajaran selalu menang.

## Pola yang terbukti

1. **Satu sumber angka.** Excel/berkas induk dibangun ulang oleh skrip pembangun; versi `b01..bN`, lama ke `_arsip`,
   konstanta `STATUS = draf|disetujui`. Satu berkas aktif per jenis, ditunjuk di berkas pintu masuk.
2. **Cek dua cara** untuk angka penting (rumus manual vs skrip, Excel vs Python, software vs tangan). Batas lolos
   ditetapkan sebelum menghitung. Yang gagal tetap dicatat dan dijelaskan (matriks `VERIFIKASI.md`, T-xx).
3. **Kenari**: setiap alat ukur/pemeriksa diberi satu kasus yang seharusnya gagal; bila tidak gagal, alatnya rusak.
4. **Hitung akibat, bukan hanya parameter**: penurunan, gaya dalam, biaya, jadwal yang ditimbulkan keputusan desain.
5. **Cek murah tiap data masukan**: hubungan fase, satuan, datum/elevasi, kondisi saat diukur.
6. **Cache hitungan berat** di disk dengan sidik masukan + skrip; jangan hitung ulang tanpa alasan.
7. **Render dulu baru simpulkan**: buka hasil (PDF, gambar, render CAD) dan lihat; ekstraksi teks tidak melihat tata letak.

## Anti-pola (pernah terjadi)

- Angka yang diketik saat demo/tutorial software dipakai sebagai data → selalu lacak ke dokumen sumber.
- "Sumber yang menang" tunggal ternyata bertentangan dengan dirinya sendiri → sapu semua kemunculan angka itu.
- Angka tampilan (dibulatkan) dipakai sebagai angka hitung; kolom yang dibulatkan sendiri-sendiri tidak menjumlah.
- Menimpa Excel dengan pustaka yang menghapus grafik/gambar → ubah lewat skrip pembangun, buka-simpan di Excel.
- Rumus bersarang panjang di Excel yang tidak bisa dijelaskan ke penilai → pecah per kolom bernama.
- Rumus di naskah beda dengan berkas kerja → cocokkan; berkas kerja yang menang.
- Gambar teknik dibuat dengan alat grafik lalu ditempel → gambar asli di CAD; teks bertumpuk diperiksa skrip DAN mata.
- Penyederhanaan model diklaim setara hanya karena bentuknya mirip → buktikan setara kekakuan/kapasitas.
- Usulan AI yang ternyata salah dihapus diam-diam → tandai "dibatalkan" dengan alasan, jangan dihapus.

## Daftar cek sebelum menyerahkan

- [ ] Setiap angka punya sumber (acuan + pasal/halaman, data uji, atau `[Asumsi: …]`); tidak ada angka karangan.
- [ ] Angka kunci dicek dua cara; hasil cek tercatat.
- [ ] Satuan dan pembulatan konsisten antar tabel, naskah, dan gambar.
- [ ] Berkas dibuka dan dilihat (render), bukan hanya "berhasil dikonversi".
- [ ] Status draf/disetujui jelas; versi lama diarsip, tidak ditimpa.
