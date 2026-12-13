"""Stop hook: catch the user's corrections, praise and standing rules into the inbox.

Claude Code sends JSON on stdin with transcript_path, session_id and cwd. We read only the transcript
lines added since the last run of this session, keep the user's own typed messages, and append the ones
that carry a signal (aturan / koreksi / pujian) to <data>/inbox.jsonl, scrubbed of emails, phone numbers
and keys. No model call, no network; it must never block or break the session, so every error is swallowed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adaptasi_lib as L  # noqa: E402

MAX_CHARS = 400
# messages that are not the user's own words
_SKIP_PREFIX = ("<", "[Request interrupted", "Caveat:", "This session is being continued")


def user_text(entry: dict) -> str:
    if entry.get("type") != "user" or entry.get("isMeta"):
        return ""
    msg = entry.get("message") or {}
    if msg.get("role") not in (None, "user"):
        return ""
    c = msg.get("content")
    if isinstance(c, str):
        text = c
    elif isinstance(c, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            return ""
        text = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    else:
        return ""
    text = text.strip()
    if not text or text.startswith(_SKIP_PREFIX):
        return ""
    return text


def collect(transcript: Path, start: int) -> tuple[list[str], int]:
    """Read from byte offset `start` to the last complete line; return texts and the new offset."""
    with transcript.open("rb") as f:
        if start > transcript.stat().st_size:
            start = 0  # file was rewritten
        f.seek(start)
        chunk = f.read()
    cut = chunk.rfind(b"\n") + 1  # leave a half-written last line for next time
    texts = []
    for raw in chunk[:cut].decode("utf-8", errors="replace").splitlines():
        try:
            t = user_text(json.loads(raw))
        except Exception:
            continue
        if t:
            texts.append(t)
    return texts, start + cut


def run(payload: dict, base: Path | None = None) -> int:
    base = base or L.data_dir()
    tp = payload.get("transcript_path")
    if not tp or not Path(tp).exists():
        return 0
    sid = str(payload.get("session_id", "tanpa-id"))[:80]
    state = base / L.STATE / "offsets"
    state.mkdir(parents=True, exist_ok=True)
    off_file = state / sid
    try:
        start = int(off_file.read_text())
    except Exception:
        start = 0
    texts, end = collect(Path(tp), start)
    cfg = L.load_config(base)
    cwd = payload.get("cwd", "")
    dom = L.domain_for(cwd, cfg)
    items = []
    for t in texts:
        kinds = L.classify(t)
        if not kinds:
            continue
        items.append({
            "tanggal": L.today(), "sesi": sid, "domain": dom, "folder": Path(cwd).name if cwd else "",
            "sinyal": kinds, "teks": L.scrub(t)[:MAX_CHARS],
        })
    L.append_inbox(base, items)
    off_file.write_text(str(end))
    return len(items)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    try:
        run(payload)
    except Exception:
        pass


if __name__ == "__main__":
    main()
