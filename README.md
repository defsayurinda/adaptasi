# Adaptasi

**AI yang belajar dari koreksimu, sehingga tidak mengulang kesalahan yang sama.**
Plugin/skill untuk Claude Code (dan ekspor ke claude.ai, ChatGPT, Gemini, Cursor, Codex). AI menangkap koreksi, pujian,
dan aturanmu, menyaringnya menjadi pelajaran berskor, memasang pelajaran terbaik di setiap sesi baru, membuang
yang gagal, dan menaikkan yang terus terbukti menjadi aturan tetap.

[English summary below](#english) · Lisensi MIT · Hanya pustaka standar Python 3.10+ · Tanpa server, tanpa API key

```
 kerja ──► TANGKAP (hook Stop) ──► kotak masuk ──► SARING (/adaptasi) ──► buku pelajaran
   ▲                                                                       │
   └──── INGAT (hook SessionStart) ◄── PERIKSA DIRI ◄── PROMOSI / PENSIUN ◄─┘
```

## Kenapa

Memori asisten AI biasanya hanya **menumpuk**. Isinya terus bertambah, tidak pernah dinilai, dan pelajaran yang salah
ikut terbawa selamanya. Adaptasi memperlakukan setiap pelajaran seperti hipotesis:

| | Memori biasa | Adaptasi |
|---|---|---|
| Sumber | AI menebak apa yang penting | Kata-katamu sendiri: koreksi, pujian, "mulai sekarang…" |
| Nilai | tidak ada | **skor**: naik bila terbukti lagi, turun bila gagal |
| Yang jelek | menumpuk | **tidur** bila tak dipakai 60 hari, **pensiun** bila gagal (diarsip, tidak dihapus) |
| Yang bagus | tetap catatan | **dipromosikan** ke aturan tetap (CLAUDE.md, SKILL.md) setelah kamu setuju |
| Konteks | semua dimuat | hanya ±12 pelajaran terbaik **untuk domain folder ini** |
| Pindah akun/AI | hilang | berkas teks di repo privatmu + ekspor ke AI lain |
| Privasi | tercampur | mesin publik, data di folder/repo privatmu; email/HP/NIK/kunci disamarkan otomatis |

## Pasang

**Lewat marketplace plugin Claude Code:**
```
/plugin marketplace add defsayurinda/adaptasi
/plugin install adaptasi@adaptasi
```

**Atau manual** (Windows/macOS/Linux):
```
git clone https://github.com/defsayurinda/adaptasi
python adaptasi/pasang.py --data ~/adaptasi-data      # folder data pribadimu (sebaiknya repo git privat)
```
Buka sesi baru. `python pasang.py --lepas` melepas hook dan salinan skill tanpa menyentuh datamu.
`--zip` membuat `dist/adaptasi.zip` untuk diunggah sebagai skill di claude.ai/Cowork.

## Pakai

Sebagian besar berjalan sendiri:

1. **Kerja seperti biasa.** Saat kamu menulis "salah, harusnya…", "mantap, setuju", atau "mulai sekarang selalu…",
   hook `Stop` mencatatnya ke `inbox.jsonl` (tanpa panggilan model, kurang dari 0,1 detik).
2. **Saat sesi baru dibuka**, hook `SessionStart` memasang pelajaran terbaik untuk domain folder itu dan
   mengingatkan bila kotak masuk sudah penuh.
3. **Ketik `/adaptasi`** (atau setujui tawaran AI): sinyal disaring menjadi pelajaran, duplikat digabung, skor
   diperbarui, lalu AI mengusulkan promosi dan pensiun dalam satu tabel.
4. AI **memeriksa diri** sebelum menyerahkan hasil (pelajaran + daftar cek modul domain) dan menulis retro
   singkat setelah tugas besar.

Perintah langsung (skrip di `plugins/adaptasi/skills/adaptasi/scripts/`):

| Perintah | Fungsi |
|---|---|
| `status.py` | jumlah pelajaran per domain/status, isi kotak masuk, calon promosi |
| `pelajaran.py tambah/naik/turun/pakai/ubah/promosi/daftar` | mengelola buku pelajaran dengan aman |
| `rapikan.py [--terapkan]` | menidurkan pelajaran yang tak dipakai, mengarsip yang pensiun |
| `ekspor.py [--domain d]` | `agents.md`, `claude-proyek.md`, `chatgpt.md`, `gemini-gem.md` dalam batas karakter |

## Folder data (milikmu, privat)

```
adaptasi-data/
├── config.json         # peta domain (potongan nama folder) + target promosi + ambang
├── profil.md           # siapa kamu, gaya jawaban, aturan keras (opsional, dipakai ekspor)
├── lessons.md          # buku pelajaran: dapat dibaca manusia dan diurai skrip
├── lessons-archive.md  # yang pensiun
├── inbox.jsonl         # sinyal mentah dari hook (sudah disamarkan)
└── ekspor/             # hasil ekspor untuk AI lain
```

Contoh lengkap ada di [`contoh/`](contoh/). Format satu pelajaran:

```markdown
### P-0007 · aktif · skor 3 · teknik · aturan
- Aturan: Setiap angka di laporan diberi sumber (acuan + pasal/halaman) atau label [Asumsi].
- Kenapa: Penilai menghitung ulang; angka tanpa sumber pernah salah dan tidak ketahuan.
- Bukti: 2026-11-20 dikoreksi; 2026-12-02 dikoreksi lagi; 2026-12-10 lolos audit
- Dibuat: 2026-11-20 · Dipakai: 2026-12-10
```

## Modul domain

Titik awal umum dari kerja nyata (kuliah teknik sipil, lomba, pendampingan lapangan, situs/aplikasi, channel video
pendek). Pelajaranmu sendiri selalu menang.

| Modul | Isi |
|---|---|
| [akademik](plugins/adaptasi/skills/adaptasi/modul/akademik.md) | laporan, skripsi, lomba blind, Daftar Perbaikan, presentasi |
| [teknik](plugins/adaptasi/skills/adaptasi/modul/teknik.md) | satu sumber angka, cek dua cara, kenari, render dulu baru simpulkan |
| [lapangan](plugins/adaptasi/skills/adaptasi/modul/lapangan.md) | pintu masuk tunggal, kabar dari pengguna, batas peran, pesan |
| [kode](plugins/adaptasi/skills/adaptasi/modul/kode.md) | cabang/PR, uji berkas yang disentuh, brief subagen tajam |
| [konten](plugins/adaptasi/skills/adaptasi/modul/konten.md) | evolusi konten, ATM vs ide original, siklus video/minggu/bulan |
| [sesi](plugins/adaptasi/skills/adaptasi/modul/sesi.md) | PROGRES pendek, serah terima, pindah akun, hemat kuota |

## Prinsip

- **Bukti atau tidak ditulis.** Setiap pelajaran membawa tanggal dan kejadian. AI tidak boleh mengarang pelajaran.
- **Satu aturan, satu rumah.** Promosi memperbarui aturan yang sudah ada, tidak menggandakannya.
- **Perubahan yang sulit dibalik perlu persetujuan.** Menambah dan menaikkan skor berjalan otomatis; mengubah,
  mempensiunkan, dan mempromosikan menunggu persetujuanmu.
- **Kecil itu cepat.** Maksimal ±30 pelajaran aktif per domain; yang berlebih digabung atau dipromosikan.
- **Gagal diam-diam.** Hook tidak pernah menghentikan sesi; error ditelan.

## Uji

```
python -m pytest -q tests
```

## Kontribusi

Lihat [CONTRIBUTING.md](CONTRIBUTING.md). Modul domain baru (hukum, kedokteran, desain, …) sangat diterima: satu
berkas `modul/<domain>.md` berisi pola terbukti, anti-pola yang pernah terjadi, dan daftar cek.

---

## English

**Adaptasi** ("adaptation" in Indonesian) is a self-improving loop for Claude Code. A `Stop` hook catches your
corrections, praise and standing rules ("from now on…") into an inbox, using no model call. The `/adaptasi` skill
distills them into **scored lessons**. A `SessionStart` hook injects the best lessons for the current folder's domain.
Lessons that go unused fall asleep, lessons that fail retire to an archive, and lessons that keep proving
themselves are promoted, with your approval, into permanent rules (CLAUDE.md / SKILL.md). Exports fit the
custom-instruction limits of claude.ai, ChatGPT, Gemini and AGENTS.md-reading agents. Stdlib-only Python; the engine
is public and your data stays in your own (private) folder. The docs are in Indonesian and the agent answers in your
language.

Install: `/plugin marketplace add defsayurinda/adaptasi`, then `/plugin install adaptasi@adaptasi`, or run
`python pasang.py --data <your-private-folder>`.
