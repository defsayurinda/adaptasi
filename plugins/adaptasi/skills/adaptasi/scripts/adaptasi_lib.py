"""Shared helpers for Adaptasi: data folder, config, lesson ledger, signal detection, scrubbing.

Standard library only (Python 3.10+), so the hooks run anywhere Claude Code runs.
The data folder holds everything personal; the engine (this repo) holds nothing personal.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
from pathlib import Path

LEDGER = "lessons.md"
ARCHIVE = "lessons-archive.md"
INBOX = "inbox.jsonl"
INBOX_DONE = "inbox-done.jsonl"
STATE = ".state"

DEFAULT_CONFIG = {
    "language": "id",
    # domain -> list of path fragments (case-insensitive) that identify it from the session's cwd
    "domains": {},
    "inject_max_lessons": 12,
    "inject_max_chars": 2500,
    "reflect_after_signals": 10,
    "reflect_after_days": 7,
    "sleep_after_days": 60,
    "retire_at_score": -2,
    "promote_at_score": 3,
    # domain -> file where proven lessons get promoted into permanent rules (CLAUDE.md, a SKILL.md, ...)
    "promote_targets": {},
    # domain -> other domains whose lessons also apply there (e.g. a contest folder: teknik also gets akademik)
    "includes": {},
    # profile used by ekspor.py, relative to the data folder (may point outside it, e.g. ../PROFIL.md)
    "profile_file": "profil.md",
}

STATUSES = ("aktif", "calon", "tidur", "pensiun")
KINDS = ("aturan", "pola", "anti-pola", "selera")

# --- signal detection -------------------------------------------------------------------------
# Only candidates: the reflection step (an LLM with judgment) decides what becomes a lesson.
_SIG = {
    "aturan": [
        r"\bmulai sekarang\b", r"\bke ?depan(nya)?\b", r"\bselalu\b", r"\bjangan pernah\b", r"\bingat(lah|kan)?\b",
        r"\bsetiap kali\b", r"\bwajib\b", r"\bharus selalu\b", r"\bcatat\b",
        r"\bfrom now on\b", r"\balways\b", r"\bnever\b", r"\bremember\b", r"\bgoing forward\b",
    ],
    "koreksi": [
        r"\bsalah\b", r"\bkeliru\b", r"\bbukan (itu|begitu|gitu|ini)\b", r"\bkurang\b", r"\bjelek\b", r"\bburuk\b",
        r"\bulang(i)?\b", r"\brevisi\b", r"\bperbaiki\b", r"\bharusnya\b", r"\bseharusnya\b", r"\btidak sesuai\b",
        r"\bnggak sesuai\b", r"\bgak sesuai\b", r"\bmasih\b.*\b(salah|kurang|jelek)\b", r"\bkok\b", r"\bjangan\b",
        r"\bwrong\b", r"\bnot what\b", r"\bredo\b", r"\bdon'?t\b", r"\bstop\b", r"\bincorrect\b",
    ],
    "pujian": [
        r"\bbagus\b", r"\bmantap\b", r"\bkeren\b", r"\bsetuju\b", r"\bsempurna\b", r"\bpas\b", r"\bsuka\b",
        r"\bmirip\b", r"\bsudah benar\b", r"\bterima kasih\b", r"\bperfect\b", r"\bgreat\b", r"\bnice\b",
        r"\blove it\b", r"\bexactly\b", r"\blgtm\b",
    ],
}
_SIG_RE = {k: [re.compile(p, re.I) for p in v] for k, v in _SIG.items()}


def classify(text: str) -> list[str]:
    """Return the signal kinds found in a user message, strongest first (aturan > koreksi > pujian)."""
    found = [k for k in ("aturan", "koreksi", "pujian") if any(r.search(text) for r in _SIG_RE[k])]
    return found


# --- privacy ----------------------------------------------------------------------------------
_SCRUB = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?<!\d)(\+?62|0)8\d{7,11}(?!\d)"), "[hp]"),
    (re.compile(r"(?<!\d)\d{16}(?!\d)"), "[nik]"),
    (re.compile(r"\b(sk|pk|ghp|gho|github_pat|xox[bp]|AIza|AQ\.)[A-Za-z0-9_\-.]{16,}"), "[kunci]"),
    (re.compile(r"\b[A-Za-z0-9_\-]{40,}\b"), "[token]"),
]


def scrub(text: str) -> str:
    for rx, rep in _SCRUB:
        text = rx.sub(rep, text)
    return text


# --- folders and config -----------------------------------------------------------------------
def data_dir() -> Path:
    """ADAPTASI_HOME, else the "data" key of ~/.adaptasi/config.json, else ~/.adaptasi."""
    env = os.environ.get("ADAPTASI_HOME")
    if env:
        return Path(env).expanduser()
    home = Path.home() / ".adaptasi"
    cfg = home / "config.json"
    if cfg.exists():
        try:
            d = json.loads(cfg.read_text(encoding="utf-8")).get("data")
            if d:
                return Path(d).expanduser()
        except Exception:
            pass
    return home


def load_config(base: Path | None = None) -> dict:
    base = base or data_dir()
    cfg = dict(DEFAULT_CONFIG)
    p = base / "config.json"
    if p.exists():
        try:
            cfg.update(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return cfg


def domain_for(cwd: str, cfg: dict) -> str:
    low = (cwd or "").replace("\\", "/").lower()
    best, best_len = "umum", 0
    for dom, frags in cfg.get("domains", {}).items():
        for f in frags:
            f2 = f.replace("\\", "/").lower()
            if f2 and f2 in low and len(f2) > best_len:
                best, best_len = dom, len(f2)
    return best


def today() -> str:
    return _dt.date.today().isoformat()


# --- lesson ledger ----------------------------------------------------------------------------
# A lesson is a markdown block, readable by people and parseable by scripts:
#
# ### P-0007 · aktif · skor 3 · konten · pola
# - Aturan: Hook 3 detik pertama berupa pernyataan salah yang mengejutkan.
# - Kenapa: Video dengan hook itu menang jauh dari video lain.
# - Bukti: 2026-12-12 data 24 jam; 2026-12-13 dikonfirmasi lagi
# - Dibuat: 2026-12-12 · Dipakai: 2026-12-13
_HEAD = re.compile(
    r"^### (P-\d{4}) · (\w+) · skor (-?\d+) · ([\w\-]+) · ([\w\-]+)\s*$"
)
_FIELD = re.compile(r"^- (Aturan|Kenapa|Bukti|Dibuat|Promosi): ?(.*)$")
LEDGER_HEADER = (
    "# Buku pelajaran\n\n"
    "Dikelola Adaptasi. Ubah lewat `/adaptasi` atau `pelajaran.py`; boleh disunting tangan asal format kepala tetap.\n"
    "Kepala: `### P-nnnn · status · skor n · domain · jenis` "
    "(status: aktif/calon/tidur/pensiun; jenis: aturan/pola/anti-pola/selera).\n"
)


def parse_lessons(text: str) -> list[dict]:
    out, cur = [], None
    for line in text.splitlines():
        m = _HEAD.match(line)
        if m:
            cur = {"id": m[1], "status": m[2], "skor": int(m[3]), "domain": m[4], "jenis": m[5],
                   "aturan": "", "kenapa": "", "bukti": "", "dibuat": "", "dipakai": "", "promosi": ""}
            out.append(cur)
            continue
        if cur is None:
            continue
        f = _FIELD.match(line)
        if not f:
            continue
        key, val = f[1].lower(), f[2].strip()
        if key == "dibuat":
            parts = [x.strip() for x in val.split("·")]
            cur["dibuat"] = parts[0]
            for x in parts[1:]:
                if x.lower().startswith("dipakai:"):
                    cur["dipakai"] = x.split(":", 1)[1].strip()
        else:
            cur[key] = val
    return out


def render_lesson(l: dict) -> str:
    lines = [f"### {l['id']} · {l['status']} · skor {l['skor']} · {l['domain']} · {l['jenis']}",
             f"- Aturan: {l['aturan']}"]
    if l.get("kenapa"):
        lines.append(f"- Kenapa: {l['kenapa']}")
    if l.get("bukti"):
        lines.append(f"- Bukti: {l['bukti']}")
    d = f"- Dibuat: {l.get('dibuat') or today()}"
    if l.get("dipakai"):
        d += f" · Dipakai: {l['dipakai']}"
    lines.append(d)
    if l.get("promosi"):
        lines.append(f"- Promosi: {l['promosi']}")
    return "\n".join(lines)


def render_ledger(lessons: list[dict]) -> str:
    order = {s: i for i, s in enumerate(STATUSES)}
    ls = sorted(lessons, key=lambda l: (l["domain"], order.get(l["status"], 9), -l["skor"], l["id"]))
    body, dom = [], None
    for l in ls:
        if l["domain"] != dom:
            dom = l["domain"]
            body.append(f"\n## {dom}\n")
        body.append(render_lesson(l) + "\n")
    return LEDGER_HEADER + "\n".join(body).rstrip() + "\n"


def read_ledger(base: Path, name: str = LEDGER) -> list[dict]:
    p = base / name
    return parse_lessons(p.read_text(encoding="utf-8")) if p.exists() else []


def write_ledger(base: Path, lessons: list[dict], name: str = LEDGER) -> None:
    base.mkdir(parents=True, exist_ok=True)
    (base / name).write_text(render_ledger(lessons), encoding="utf-8")


def next_id(lessons: list[dict]) -> str:
    n = max((int(l["id"][2:]) for l in lessons), default=0)
    return f"P-{n + 1:04d}"


def relevant(lessons: list[dict], domain: str, limit: int, also: list[str] | None = None) -> list[dict]:
    """Active lessons for this domain, then included domains, then the general ones; best first."""
    rank = {domain: 0, **{d: 1 for d in (also or []) if d != domain}, "umum": 2}
    pick = [l for l in lessons if l["status"] == "aktif" and l["domain"] in rank]
    pick.sort(key=lambda l: (rank[l["domain"]], -l["skor"], l["id"]))
    return pick[:limit]


# --- inbox ------------------------------------------------------------------------------------
def read_inbox(base: Path) -> list[dict]:
    p = base / INBOX
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except Exception:
            continue
    return out


def append_inbox(base: Path, items: list[dict]) -> None:
    if not items:
        return
    base.mkdir(parents=True, exist_ok=True)
    with (base / INBOX).open("a", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")


def last_reflection(base: Path) -> str:
    p = base / STATE / "last-reflection"
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def mark_reflection(base: Path) -> None:
    (base / STATE).mkdir(parents=True, exist_ok=True)
    (base / STATE / "last-reflection").write_text(today(), encoding="utf-8")
