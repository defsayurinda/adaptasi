"""Edit the lesson ledger safely (used by the /adaptasi skill; also fine by hand).

  pelajaran.py tambah --domain konten --jenis pola --aturan "..." [--kenapa "..."] [--bukti "..."] [--status calon]
  pelajaran.py naik P-0003 [--bukti "..."]     # proven again: skor +1, calon -> aktif at skor >= 1
  pelajaran.py turun P-0003 [--bukti "..."]    # failed or contradicted: skor -1
  pelajaran.py pakai P-0003 [P-0007 ...]       # used this session: refresh "Dipakai" (keeps it awake)
  pelajaran.py ubah P-0003 --aturan "..."      # reword / move domain / change status
  pelajaran.py promosi P-0003 --ke "path/to/CLAUDE.md"   # mark as promoted into a permanent rule file
  pelajaran.py daftar [--domain konten] [--status aktif]
  pelajaran.py selesai-inbox                   # move the processed inbox to inbox-done.jsonl, stamp reflection
Data folder: ADAPTASI_HOME or ~/.adaptasi (see adaptasi_lib.data_dir).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402


def _find(lessons, pid):
    for l in lessons:
        if l["id"] == pid:
            return l
    raise SystemExit(f"{pid} tidak ada")


def _add_evidence(l, text):
    if text:
        l["bukti"] = (l["bukti"] + "; " if l["bukti"] else "") + f"{L.today()} {text}"


def main(argv=None, base: Path | None = None) -> str:
    base = base or L.data_dir()
    p = argparse.ArgumentParser(prog="pelajaran.py")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tambah")
    t.add_argument("--domain", default="umum")
    t.add_argument("--jenis", default="pola", choices=L.KINDS)
    t.add_argument("--aturan", required=True)
    t.add_argument("--kenapa", default="")
    t.add_argument("--bukti", default="")
    t.add_argument("--status", default="aktif", choices=L.STATUSES)
    for name in ("naik", "turun"):
        s = sub.add_parser(name)
        s.add_argument("id")
        s.add_argument("--bukti", default="")
    s = sub.add_parser("pakai")
    s.add_argument("ids", nargs="+")
    u = sub.add_parser("ubah")
    u.add_argument("id")
    for f in ("aturan", "kenapa", "domain"):
        u.add_argument(f"--{f}")
    u.add_argument("--jenis", choices=L.KINDS)
    u.add_argument("--status", choices=L.STATUSES)
    pr = sub.add_parser("promosi")
    pr.add_argument("id")
    pr.add_argument("--ke", required=True)
    d = sub.add_parser("daftar")
    d.add_argument("--domain")
    d.add_argument("--status")
    sub.add_parser("selesai-inbox")
    a = p.parse_args(argv)

    lessons = L.read_ledger(base)
    msg = ""
    if a.cmd == "tambah":
        dup = [l for l in lessons if l["aturan"].strip().lower() == a.aturan.strip().lower()]
        if dup:
            return f"sudah ada sebagai {dup[0]['id']}; pakai 'naik' bila terbukti lagi"
        l = {"id": L.next_id(lessons + L.read_ledger(base, L.ARCHIVE)),"status": a.status, "skor": 1 if a.status == "aktif" else 0,
             "domain": a.domain, "jenis": a.jenis, "aturan": a.aturan, "kenapa": a.kenapa, "bukti": "",
             "dibuat": L.today(), "dipakai": "", "promosi": ""}
        _add_evidence(l, a.bukti)
        lessons.append(l)
        msg = f"{l['id']} ditambah ({l['domain']}, {l['status']})"
    elif a.cmd in ("naik", "turun"):
        l = _find(lessons, a.id)
        l["skor"] += 1 if a.cmd == "naik" else -1
        _add_evidence(l, a.bukti)
        if a.cmd == "naik":
            l["dipakai"] = L.today()
            if l["status"] in ("calon", "tidur") and l["skor"] >= 1:
                l["status"] = "aktif"
        cfg = L.load_config(base)
        if l["skor"] <= int(cfg["retire_at_score"]):
            l["status"] = "pensiun"
        msg = f"{l['id']} skor {l['skor']} ({l['status']})"
    elif a.cmd == "pakai":
        for pid in a.ids:
            _find(lessons, pid)["dipakai"] = L.today()
        msg = f"{len(a.ids)} pelajaran ditandai dipakai"
    elif a.cmd == "ubah":
        l = _find(lessons, a.id)
        for f in ("aturan", "kenapa", "domain", "jenis", "status"):
            if getattr(a, f):
                l[f] = getattr(a, f)
        msg = f"{l['id']} diubah"
    elif a.cmd == "promosi":
        l = _find(lessons, a.id)
        l["promosi"] = f"{L.today()} -> {a.ke}"
        msg = f"{l['id']} ditandai dipromosikan ke {a.ke}"
    elif a.cmd == "daftar":
        rows = [l for l in lessons if (not a.domain or l["domain"] == a.domain)
                and (not a.status or l["status"] == a.status)]
        return "\n".join(f"{l['id']} | {l['status']} | {l['skor']} | {l['domain']} | {l['jenis']} | {l['aturan']}"
                         for l in rows) or "(kosong)"
    elif a.cmd == "selesai-inbox":
        src = base / L.INBOX
        if src.exists():
            with (base / L.INBOX_DONE).open("a", encoding="utf-8") as f:
                f.write(src.read_text(encoding="utf-8"))
            src.unlink()
        L.mark_reflection(base)
        return "inbox dipindah ke inbox-done.jsonl; tanggal refleksi dicatat"
    L.write_ledger(base, lessons)
    return msg


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main())
