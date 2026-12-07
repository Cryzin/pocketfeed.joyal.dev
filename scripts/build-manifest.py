#!/usr/bin/env python3
"""Builds downloads/latest.json from the files in downloads/.

Drop installers into downloads/ with the version in the name, for example:
    Pocketfeed-2.0-windows-x64.exe
    Pocketfeed-2.0-mac-universal.dmg   (or .zip)
    Pocketfeed-2.0-android.apk
The site shows the highest version as the latest and lists older ones.

Optional files in downloads/:
    notes-2.0.txt   one release note per line, shown under the downloads
    signed.txt        platforms that are code signed, one per line: windows, mac, android
"""
import hashlib, json, re, subprocess, sys, datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DL = ROOT / "downloads"
PLATFORM = {".exe": "windows", ".dmg": "mac", ".apk": "android", ".zip": "mac"}
VERSION = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?(?:-(?:alpha|beta|rc)[0-9.]*)?")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

try:
    from zoneinfo import ZoneInfo
    CENTRAL = ZoneInfo("America/Chicago")  # CST in winter, CDT in summer
except Exception:
    CENTRAL = datetime.timezone(datetime.timedelta(hours=-6))  # CST

def commit_date(p):
    """The release date as a calendar day in US Central time, from the file's last commit."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cI", "--", str(p)], cwd=ROOT,
                             capture_output=True, text=True).stdout.strip()
        if out:
            return datetime.datetime.fromisoformat(out).astimezone(CENTRAL).date().isoformat()
    except Exception:
        pass
    return datetime.datetime.fromtimestamp(p.stat().st_mtime, CENTRAL).date().isoformat()

def main():
    DL.mkdir(exist_ok=True)
    releases = {}
    for p in sorted(DL.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in PLATFORM:
            continue
        if p.suffix.lower() == ".zip" and "mac" not in p.name.lower():
            continue  # only a zip with "mac" in its name is treated as the Mac app
        m = VERSION.search(p.name)
        if not m:
            print(f"skipped (no version like 2.0 or 2.0.1 in the name): {p.name}", file=sys.stderr)
            continue
        ver = m.group(0)
        key = tuple(int(x or 0) for x in m.groups())
        r = releases.setdefault(ver, {"key": key, "files": {}, "dates": []})
        plat = PLATFORM[p.suffix.lower()]
        if plat in r["files"]:
            print(f"warning: more than one {plat} file for {ver}, using {p.name}", file=sys.stderr)
        r["files"][plat] = {
            "name": p.name,
            "url": quote(p.relative_to(ROOT).as_posix()),
            "size": p.stat().st_size,
            "sha256": sha256(p),
        }
        r["dates"].append(commit_date(p))

    signed = set()
    sf = DL / "signed.txt"
    if sf.exists():
        signed = {l.strip().lower() for l in sf.read_text().splitlines() if l.strip()}

    out = []
    for ver, r in sorted(releases.items(), key=lambda kv: kv[1]["key"], reverse=True):
        for plat, f in r["files"].items():
            f["signed"] = plat in signed
        notes = []
        for nf in DL.rglob(f"notes-{ver}.txt"):
            notes = [l.strip() for l in nf.read_text().splitlines() if l.strip()]
        out.append({"version": ver, "date": max(r["dates"]), "notes": notes, "files": r["files"]})

    (DL / "latest.json").write_text(json.dumps({"releases": out}, indent=2) + "\n")
    print(f"wrote downloads/latest.json with {len(out)} release(s)")

if __name__ == "__main__":
    main()
