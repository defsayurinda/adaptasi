import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins" / "adaptasi" / "skills" / "adaptasi" / "scripts"))

import adaptasi_lib as L  # noqa: E402
import ekspor  # noqa: E402
import ingat  # noqa: E402
import pelajaran  # noqa: E402
import rapikan  # noqa: E402
import status  # noqa: E402
import tangkap  # noqa: E402


def _cfg(base, **extra):
    cfg = {"domains": {"konten": ["Konten"], "teknik": ["Studi Kasus"]}, **extra}
    base.mkdir(parents=True, exist_ok=True)
    (base / "config.json").write_text(json.dumps(cfg), encoding="utf-8")


def test_classify_and_canary():
    assert L.classify("mulai sekarang selalu pakai tabel") [0] == "aturan"
    assert "koreksi" in L.classify("ini salah, harusnya 12 kN")
    assert L.classify("mantap, setuju") == ["pujian"]
    assert L.classify("buatkan grafik penurunan") == []  # canary: neutral request must not be a signal


def test_scrub():
    s = L.scrub("hubungi nama@example.com atau 080000000000, key AQ.abcdefghijklmnopqrstu, nik 1234567890123456")
    assert "@" not in s and "08000" not in s and "AQ.abc" not in s and "1234567890123456" not in s


def test_domain_longest_match():
    cfg = {"domains": {"a": ["Semster 7"], "b": ["Semster 7/Konten"]}}
    assert L.domain_for(r"C:\x\Semster 7\Konten\karya", cfg) == "b"
    assert L.domain_for("/tmp/lain", cfg) == "umum"


def test_ledger_roundtrip(tmp_path):
    pelajaran.main(["tambah", "--domain", "teknik", "--jenis", "aturan", "--aturan", "Setiap angka diberi sumber",
                    "--bukti", "dikoreksi"], tmp_path)
    pelajaran.main(["tambah", "--domain", "teknik", "--aturan", "Setiap angka diberi sumber"], tmp_path)  # duplicate
    ls = L.read_ledger(tmp_path)
    assert len(ls) == 1 and ls[0]["id"] == "P-0001" and ls[0]["skor"] == 1 and ls[0]["bukti"].endswith("dikoreksi")
    pelajaran.main(["naik", "P-0001"], tmp_path)
    pelajaran.main(["pakai", "P-0001"], tmp_path)
    l = L.read_ledger(tmp_path)[0]
    assert l["skor"] == 2 and l["dipakai"] == L.today()
    assert L.parse_lessons(L.render_ledger([l]))[0] == l


def test_retire_by_score(tmp_path):
    _cfg(tmp_path)
    pelajaran.main(["tambah", "--aturan", "x", "--status", "calon"], tmp_path)
    pelajaran.main(["turun", "P-0001"], tmp_path)
    pelajaran.main(["turun", "P-0001"], tmp_path)
    assert L.read_ledger(tmp_path)[0]["status"] == "pensiun"
    rapikan.run(True, tmp_path)
    assert L.read_ledger(tmp_path) == [] and L.read_ledger(tmp_path, L.ARCHIVE)[0]["aturan"] == "x"
    assert "Tidak ada" in rapikan.run(True, tmp_path)
    pelajaran.main(["tambah", "--aturan", "y"], tmp_path)
    lessons = L.read_ledger(tmp_path)
    next(l for l in lessons if l["aturan"] == "y")["dipakai"] = "2020-01-01"
    L.write_ledger(tmp_path, lessons)
    assert "tidur" in rapikan.run(False, tmp_path)
    rapikan.run(True, tmp_path)
    st = {l["aturan"]: l["status"] for l in L.read_ledger(tmp_path)}
    assert st["y"] == "tidur"


def _transcript(path, msgs):
    with path.open("w", encoding="utf-8") as f:
        for role, content in msgs:
            f.write(json.dumps({"type": role, "message": {"role": role, "content": content}}) + "\n")


def test_tangkap_incremental(tmp_path):
    base = tmp_path / "data"
    _cfg(base)
    tr = tmp_path / "t.jsonl"
    _transcript(tr, [("user", "buat video baru"), ("assistant", "ok"),
                     ("user", "hook-nya kurang, mulai sekarang selalu 3 detik"),
                     ("user", [{"type": "tool_result", "content": "salah"}]),
                     ("user", "<system-reminder>jangan</system-reminder>")])
    payload = {"transcript_path": str(tr), "session_id": "s1", "cwd": r"C:\a\Konten channel"}
    assert tangkap.run(payload, base) == 1
    assert tangkap.run(payload, base) == 0  # nothing new
    with tr.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "mantap, setuju"}}) + "\n")
    assert tangkap.run(payload, base) == 1
    inbox = L.read_inbox(base)
    assert inbox[0]["domain"] == "konten" and inbox[0]["sinyal"][0] == "aturan" and inbox[1]["sinyal"] == ["pujian"]


def test_ingat_and_status_and_export(tmp_path):
    _cfg(tmp_path, reflect_after_signals=1)
    pelajaran.main(["tambah", "--domain", "konten", "--aturan", "Hook 3 detik pertama"], tmp_path)
    pelajaran.main(["tambah", "--domain", "teknik", "--aturan", "Cek dua cara"], tmp_path)
    pelajaran.main(["tambah", "--domain", "umum", "--jenis", "selera", "--aturan", "Jawaban di kalimat pertama"], tmp_path)
    L.append_inbox(tmp_path, [{"sinyal": ["koreksi"], "teks": "kurang", "domain": "konten"}])
    out = ingat.build(r"C:\x\Konten channel", tmp_path)
    assert "Hook 3 detik" in out and "kalimat pertama" in out and "Cek dua cara" not in out and "/adaptasi" in out
    assert ingat.build(r"C:\x", tmp_path / "tidak-ada") == ""
    assert "Kotak masuk: 1" in status.run(tmp_path)
    ekspor.run("konten", tmp_path)
    chat = (tmp_path / "ekspor" / "chatgpt.md").read_text(encoding="utf-8")
    assert len(chat) <= 1500 and "Hook 3 detik" in chat
    pelajaran.main(["selesai-inbox"], tmp_path)
    assert L.read_inbox(tmp_path) == [] and L.last_reflection(tmp_path) == L.today()


def test_ids_not_reused_after_archive(tmp_path):
    _cfg(tmp_path)
    pelajaran.main(["tambah", "--aturan", "a"], tmp_path)
    pelajaran.main(["ubah", "P-0001", "--status", "pensiun"], tmp_path)
    rapikan.run(True, tmp_path)
    pelajaran.main(["tambah", "--aturan", "b"], tmp_path)
    assert L.read_ledger(tmp_path)[0]["id"] == "P-0002"


def test_installer_idempotent(tmp_path):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import pasang
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude" / "settings.json").write_text('{"model": "x", "hooks": {"Stop": []}}', encoding="utf-8")
    pasang.main(["--data", str(tmp_path / "data")], home)
    assert "sudah terdaftar" in pasang.main([], home)
    s = json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert s["model"] == "x" and len(s["hooks"]["Stop"]) == 1 and len(s["hooks"]["SessionStart"]) == 1
    assert (home / ".claude" / "skills" / "adaptasi" / "scripts" / "tangkap.py").exists()
    assert json.loads((home / ".adaptasi" / "config.json").read_text())["data"].endswith("data")
    pasang.main(["--lepas"], home)
    s = json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert s["hooks"]["Stop"] == [] and not (home / ".claude" / "skills" / "adaptasi").exists()


def test_includes(tmp_path):
    _cfg(tmp_path, includes={"teknik": ["akademik"]})
    pelajaran.main(["tambah", "--domain", "akademik", "--aturan", "Sapu identitas"], tmp_path)
    pelajaran.main(["tambah", "--domain", "konten", "--aturan", "Hook"], tmp_path)
    out = ingat.build(r"C:\x\Studi Kasus", tmp_path)
    assert "Sapu identitas" in out and "Hook" not in out
