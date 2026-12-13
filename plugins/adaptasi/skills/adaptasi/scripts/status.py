"""One-screen status: lessons per domain and status, inbox size by signal, last reflection, promotion candidates."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402


def run(base: Path | None = None) -> str:
    base = base or L.data_dir()
    cfg = L.load_config(base)
    lessons = L.read_ledger(base)
    inbox = L.read_inbox(base)
    out = [f"Data: {base}", f"Refleksi terakhir: {L.last_reflection(base) or 'belum pernah'}"]
    per = Counter((l["domain"], l["status"]) for l in lessons)
    doms = sorted({d for d, _ in per})
    if doms:
        out.append("| domain | " + " | ".join(L.STATUSES) + " |")
        out.append("|---|" + "---|" * len(L.STATUSES))
        for d in doms:
            out.append(f"| {d} | " + " | ".join(str(per[(d, s)]) for s in L.STATUSES) + " |")
    else:
        out.append("Buku pelajaran masih kosong.")
    sig = Counter(s for i in inbox for s in i.get("sinyal", [])[:1])
    out.append(f"Kotak masuk: {len(inbox)} sinyal " + (str(dict(sig)) if sig else ""))
    promo = [l for l in lessons if l["status"] == "aktif" and l["skor"] >= int(cfg["promote_at_score"])
             and not l.get("promosi")]
    if promo:
        out.append("Calon promosi ke aturan tetap: " + ", ".join(f"{l['id']} ({l['domain']})" for l in promo))
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(run())
