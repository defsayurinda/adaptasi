"""Install Adaptasi into Claude Code without the plugin marketplace (works on Windows, macOS, Linux).

  python pasang.py [--data <folder data pribadi>] [--zip] [--lepas]

- copies plugins/adaptasi/skills/adaptasi to ~/.claude/skills/adaptasi (marked .dari-adaptasi; edit the repo, not the copy)
- registers the SessionStart (ingat.py) and Stop (tangkap.py) hooks in ~/.claude/settings.json (backup: settings.json.bak),
  idempotent: running it again changes nothing
- --data: writes ~/.adaptasi/config.json {"data": ...} so the hooks find your private data folder
- --zip: makes dist/adaptasi.zip to upload as a skill in claude.ai / Cowork
- --lepas: removes the hooks and the installed copy (your data is never touched)
If you installed through `/plugin marketplace add`, you do not need this script.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "plugins" / "adaptasi" / "skills" / "adaptasi"
MARK = ".dari-adaptasi"
HOOKS = {"SessionStart": "ingat.py", "Stop": "tangkap.py"}


def _settings_edit(settings: Path, fn) -> bool:
    data = json.loads(settings.read_text(encoding="utf-8")) if settings.exists() else {}
    changed = fn(data)
    if changed:
        if settings.exists():
            shutil.copyfile(settings, settings.with_name(settings.name + ".bak"))
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def register(settings: Path, python: str, scripts: Path) -> bool:
    def fn(data):
        changed = False
        hooks = data.setdefault("hooks", {})
        for event, script in HOOKS.items():
            entries = hooks.setdefault(event, [])
            if any(script in h.get("command", "") and "adaptasi" in h.get("command", "")
                   for e in entries for h in e.get("hooks", [])):
                continue
            cmd = f'"{python}" "{scripts / script}"'.replace("\\", "/")
            entries.append({"hooks": [{"type": "command", "command": cmd, "timeout": 10}]})
            changed = True
        return changed
    return _settings_edit(settings, fn)


def unregister(settings: Path) -> bool:
    def fn(data):
        changed = False
        for event, script in HOOKS.items():
            entries = data.get("hooks", {}).get(event, [])
            keep = [e for e in entries if not any(script in h.get("command", "") and "adaptasi" in h.get("command", "")
                                                   for h in e.get("hooks", []))]
            if len(keep) != len(entries):
                data["hooks"][event] = keep
                changed = True
        return changed
    return _settings_edit(settings, fn) if settings.exists() else False


def main(argv=None, home: Path | None = None) -> str:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--lepas", action="store_true")
    a = ap.parse_args(argv)
    home = home or Path.home()
    claude = home / ".claude"
    dest = claude / "skills" / "adaptasi"
    settings = claude / "settings.json"
    out = []
    if a.lepas:
        out.append("hook dilepas" if unregister(settings) else "hook tidak terdaftar")
        if (dest / MARK).exists():
            shutil.rmtree(dest)
            out.append(f"salinan {dest} dihapus")
        return "\n".join(out)
    if dest.exists():
        if not (dest / MARK).exists():
            return f"BERHENTI: {dest} sudah ada dan bukan salinan Adaptasi; pindahkan dulu."
        shutil.rmtree(dest)
    shutil.copytree(SKILL, dest, ignore=shutil.ignore_patterns("__pycache__"))
    (dest / MARK).write_text("Salinan Adaptasi; ubah di repo lalu jalankan pasang.py lagi.\n", encoding="utf-8")
    out.append(f"skill -> {dest}")
    out.append("hook didaftarkan" if register(settings, sys.executable, dest / "scripts") else "hook sudah terdaftar")
    if a.data:
        cfg_dir = home / ".adaptasi"
        cfg_dir.mkdir(parents=True, exist_ok=True)
        cfg_p = cfg_dir / "config.json"
        cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.exists() else {}
        cfg["data"] = str(Path(a.data).expanduser().resolve())
        cfg_p.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        out.append(f"folder data -> {cfg['data']}")
    if a.zip:
        dist = ROOT / "dist"
        dist.mkdir(exist_ok=True)
        shutil.make_archive(str(dist / "adaptasi"), "zip", SKILL.parent, "adaptasi")
        out.append(f"zip -> {dist / 'adaptasi.zip'}")
    out.append("Selesai. Buka sesi baru supaya skill dan hook terbaca.")
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main())
