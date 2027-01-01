#!/usr/bin/env python3
"""Rebuild index.html from src/base/index.html plus src/build/changes.json.

Usage (from the repo root):
    python3 src/build/build.py

No dependencies beyond the Python 3 standard library. The script refuses to
run if src/base/index.html no longer matches the base hash recorded in
changes.json, and it verifies the SHA-256 of the result before writing.
"""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / "src" / "base" / "index.html"
DATA = ROOT / "src" / "build" / "changes.json"
OUT = ROOT / "index.html"


def main() -> int:
    spec = json.loads(DATA.read_text(encoding="utf-8"))
    base_bytes = BASE.read_bytes()
    base_sha = hashlib.sha256(base_bytes).hexdigest()
    if base_sha != spec["base_sha256"]:
        print("src/base/index.html is not the recorded base (%s)" % base_sha, file=sys.stderr)
        print("If you changed the base on purpose, run: python3 src/build/rebuild-diff.py", file=sys.stderr)
        return 1

    lines = base_bytes.decode("utf-8").split("\n")
    for edit in sorted(spec["edits"], key=lambda e: e["i1"], reverse=True):
        lines[edit["i1"]:edit["i2"]] = edit["lines"]

    out = "\n".join(lines).encode("utf-8")
    sha = hashlib.sha256(out).hexdigest()
    if sha != spec["result_sha256"]:
        print("build hash mismatch:\n  got      %s\n  expected %s" % (sha, spec["result_sha256"]), file=sys.stderr)
        return 1

    OUT.write_bytes(out)
    print("built %s (%d bytes, %s)" % (OUT, len(out), sha[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
