#!/usr/bin/env python3
"""Verify the committed Holochain executables against holochain-binaries.manifest.json.

Fails (exit 1) when a listed binary is missing or its SHA-256 differs, and when a hc/holochain executable exists in
the repository that the manifest does not list. Run from anywhere: paths are resolved from the repository root.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "holochain-binaries.manifest.json"
NAME = re.compile(r"(^|/)(hc|holochain)(-[0-9][0-9.]*)?\.exe$", re.IGNORECASE)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    errors = []
    listed = set()
    for entry in manifest["binaries"]:
        for key in ("path", "sha256", "version", "upstreamRelease", "upstreamTag"):
            if not entry.get(key):
                errors.append(f"manifest entry {entry.get('path')!r} has no {key}")
        listed.add(entry["path"])
        p = ROOT / entry["path"]
        if not p.is_file():
            errors.append(f"MISSING: {entry['path']}")
        elif sha256(p) != entry["sha256"].lower():
            errors.append(f"HASH MISMATCH: {entry['path']} is {sha256(p)}, manifest says {entry['sha256']}")
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    for f in tracked:
        if NAME.search(f) and f not in listed:
            errors.append(f"NOT IN MANIFEST: {f}")
    if errors:
        print("Holochain binary verification FAILED:")
        for e in errors:
            print("  " + e)
        return 1
    print(f"PASS: {len(listed)} Holochain binaries match holochain-binaries.manifest.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
