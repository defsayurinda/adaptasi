"""Export profile + best lessons for AIs that cannot run hooks (claude.ai Projects, ChatGPT, Gemini, Cursor, ...).

  ekspor.py                      # all targets into <data>/ekspor/
  ekspor.py --domain konten      # only that domain's lessons (+ umum)

Targets and their character budgets (custom-instruction limits change; check before trusting them):
  agents.md        AGENTS.md block for Codex / Cursor / Antigravity / any repo-reading agent (no hard limit)
  claude-proyek.md claude.ai Project instructions
  chatgpt.md       ChatGPT custom instructions ("how should ChatGPT respond", ~1500 chars)
  gemini-gem.md    Gemini Gem instructions
The profile (config key profile_file, default profil.md in the data folder; optional) is put first, trimmed to fit.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402

TARGETS = {"agents.md": 12000, "claude-proyek.md": 8000, "chatgpt.md": 1500, "gemini-gem.md": 4000}


def build(lessons: list[dict], profile: str, limit: int, domain: str | None) -> str:
    pick = [l for l in lessons if l["status"] == "aktif" and (not domain or l["domain"] in (domain, "umum"))]
    pick.sort(key=lambda l: (-l["skor"], l["id"]))
    head = "## Pelajaran yang sudah terbukti (diperbarui otomatis oleh Adaptasi)\n"
    tail = ("\nBila saya mengoreksi sesuatu yang berulang, ingatkan saya untuk mencatatnya sebagai pelajaran.\n")
    prof = profile.strip()
    budget = limit - len(head) - len(tail)
    if prof:
        prof = prof[: max(0, int(budget * 0.45))].rstrip() + "\n\n"
    out, used = [], len(prof)
    for l in pick:
        line = f"- [{l['domain']}] {l['aturan']}\n"
        if used + len(line) > budget:
            break
        out.append(line)
        used += len(line)
    return (prof + head + "".join(out) + tail)[:limit]


def run(domain: str | None = None, base: Path | None = None) -> str:
    base = base or L.data_dir()
    lessons = L.read_ledger(base)
    prof_p = (base / L.load_config(base).get("profile_file", "profil.md")).resolve()
    profile = prof_p.read_text(encoding="utf-8") if prof_p.exists() else ""
    dest = base / "ekspor"
    dest.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, limit in TARGETS.items():
        text = build(lessons, profile, limit, domain)
        (dest / name).write_text(text, encoding="utf-8")
        lines.append(f"{name}: {len(text)}/{limit} karakter")
    return f"Ditulis ke {dest}\n" + "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain")
    print(run(ap.parse_args().domain))
