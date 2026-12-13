"""SessionStart hook: put the best lessons for this folder's domain into the new session's context.

Prints a short block (stdout becomes context for SessionStart hooks): the top active lessons for the domain
plus the general ones, capped in count and characters, and a nudge to run /adaptasi when the inbox is full or
the last reflection is old. Prints nothing when there is nothing useful, so it costs no tokens then.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402


def build(cwd: str, base: Path | None = None) -> str:
    base = base or L.data_dir()
    if not base.exists():
        return ""
    cfg = L.load_config(base)
    dom = L.domain_for(cwd, cfg)
    lessons = L.relevant(L.read_ledger(base), dom, int(cfg["inject_max_lessons"]),
                         cfg.get("includes", {}).get(dom, []))
    out = []
    if lessons:
        out.append(f"[Adaptasi] Pelajaran untuk domain '{dom}' (terapkan diam-diam; sebut ID bila sebuah pelajaran "
                   f"menentukan keputusan, supaya bisa dinilai):")
        used = len(out[0])
        for l in lessons:
            line = f"- {l['id']} ({l['jenis']}, skor {l['skor']}): {l['aturan']}"
            if used + len(line) > int(cfg["inject_max_chars"]):
                out.append("- ... (lainnya: baca lessons.md)")
                break
            out.append(line)
            used += len(line)
    pending = L.read_inbox(base)
    last = L.last_reflection(base)
    old = False
    if last:
        try:
            old = (dt.date.today() - dt.date.fromisoformat(last)).days >= int(cfg["reflect_after_days"])
        except ValueError:
            old = True
    if len(pending) >= int(cfg["reflect_after_signals"]) or (pending and (old or not last)):
        out.append(f"[Adaptasi] Kotak masuk berisi {len(pending)} sinyal (koreksi/pujian/aturan) belum disaring. "
                   f"Di akhir tugas ini tawarkan satu baris: \"Jalankan /adaptasi untuk menyaringnya?\"")
    if out:
        out.append(f"[Adaptasi] Data: {base}")
    return "\n".join(out)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}
    try:
        text = build(payload.get("cwd", ""))
    except Exception:
        text = ""
    if text:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
