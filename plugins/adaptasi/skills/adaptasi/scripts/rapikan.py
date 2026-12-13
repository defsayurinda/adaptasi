"""Keep the ledger small and honest: forget what is not used, drop what failed.

  rapikan.py            # show what would change (dry run)
  rapikan.py --terapkan # apply

Rules (thresholds in config.json):
- aktif, not used for `sleep_after_days` days      -> tidur   (still kept, not injected)
- any status with skor <= `retire_at_score`         -> pensiun (moved to lessons-archive.md)
- calon older than `sleep_after_days` and skor <= 0 -> pensiun (never proven)
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402


def _age(day: str) -> int:
    try:
        return (dt.date.today() - dt.date.fromisoformat(day[:10])).days
    except Exception:
        return 0


def plan(lessons: list[dict], cfg: dict) -> list[tuple[dict, str, str]]:
    changes = []
    sleep, retire = int(cfg["sleep_after_days"]), int(cfg["retire_at_score"])
    for l in lessons:
        last = l.get("dipakai") or l.get("dibuat") or ""
        if l["status"] != "pensiun" and l["skor"] <= retire:
            changes.append((l, "pensiun", f"skor {l['skor']}"))
        elif l["status"] == "calon" and l["skor"] <= 0 and _age(l.get("dibuat", "")) >= sleep:
            changes.append((l, "pensiun", f"calon tak terbukti {_age(l.get('dibuat', ''))} hari"))
        elif l["status"] == "aktif" and last and _age(last) >= sleep:
            changes.append((l, "tidur", f"tidak dipakai {_age(last)} hari"))
    return changes


def run(apply: bool, base: Path | None = None) -> str:
    base = base or L.data_dir()
    cfg = L.load_config(base)
    lessons = L.read_ledger(base)
    changes = plan(lessons, cfg)
    retired = [l for l in lessons if l["status"] == "pensiun"]
    if not changes and not retired:
        return "Tidak ada yang perlu dirapikan."
    lines = [f"{l['id']}: {l['status']} -> {new} ({why}) | {l['aturan'][:80]}" for l, new, why in changes]
    lines += [f"{l['id']}: pensiun -> arsip | {l['aturan'][:80]}" for l in retired]
    if apply:
        for l, new, _ in changes:
            l["status"] = new
        keep = [l for l in lessons if l["status"] != "pensiun"]
        gone = [l for l in lessons if l["status"] == "pensiun"]
        if gone:
            arch = L.read_ledger(base, L.ARCHIVE)
            known = {l["id"] for l in arch}
            L.write_ledger(base, arch + [l for l in gone if l["id"] not in known], L.ARCHIVE)
        L.write_ledger(base, keep)
        lines.append(f"Diterapkan: {len(changes)} perubahan.")
    else:
        lines.append("Uji kering. Tambahkan --terapkan untuk menjalankan.")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(run("--terapkan" in sys.argv))
