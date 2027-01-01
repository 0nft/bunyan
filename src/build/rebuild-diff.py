#!/usr/bin/env python3
"""Refresh src/build/changes.json after editing index.html by hand.

Workflow:
    1. edit index.html (the game is one file; that is the source you change)
    2. python3 src/build/rebuild-diff.py
    3. commit index.html and src/build/changes.json together

The script records the ordered line edits between src/base/index.html and the
current index.html, plus both SHA-256 hashes, so src/build/build.py can rebuild
index.html byte-for-byte from the base.
"""
import difflib
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / "src" / "base" / "index.html"
DATA = ROOT / "src" / "build" / "changes.json"
OUT = ROOT / "index.html"


def main() -> int:
    base_bytes = BASE.read_bytes()
    out_bytes = OUT.read_bytes()
    base = base_bytes.decode("utf-8").split("\n")
    cur = out_bytes.decode("utf-8").split("\n")

    sm = difflib.SequenceMatcher(None, base, cur, autojunk=False)
    edits = [
        {"op": tag, "i1": i1, "i2": i2, "lines": cur[j1:j2]}
        for tag, i1, i2, j1, j2 in sm.get_opcodes()
        if tag != "equal"
    ]
    spec = {
        "note": "Ordered line edits that turn src/base/index.html into index.html. Applied from the end backwards so line numbers stay valid.",
        "base_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "result_sha256": hashlib.sha256(out_bytes).hexdigest(),
        "base_lines": len(base),
        "result_lines": len(cur),
        "edits": edits,
    }
    DATA.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("recorded %d edits, result %s" % (len(edits), spec["result_sha256"][:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
