#!/usr/bin/env python3
"""Validate a workout JSON file and print the logger link.

Usage:
  python3 encode.py workout.json        # prints https://…/#z=…
  cat workout.json | python3 encode.py  # same, from stdin
  python3 encode.py workout.json --json # prints the #j= fallback link too

Encoding: compact JSON -> raw DEFLATE (no zlib header) -> base64url, no padding.
"""
import base64
import json
import sys
import urllib.parse
import zlib

SITE = "https://grantrisk.github.io/workout-logger/"
METRICS = ("reps", "secs", "dist")


def validate(w):
    errs = []
    if not isinstance(w, dict):
        return ["workout must be a JSON object"]
    blocks = w.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errs.append('"blocks" must be a non-empty array')
        return errs
    for bi, b in enumerate(blocks, 1):
        ex = b.get("ex")
        if not isinstance(ex, list) or not ex:
            errs.append(f'block {bi}: "ex" must be a non-empty array')
            continue
        sets = b.get("sets", 1)
        for ei, e in enumerate(ex, 1):
            where = f"block {bi} exercise {ei} ({e.get('name', '?')})"
            if not e.get("name"):
                errs.append(f"{where}: missing name")
            present = [m for m in METRICS if e.get(m) not in (None, "")]
            if len(present) != 1:
                errs.append(f"{where}: needs exactly one of reps/secs/dist, has {present or 'none'}")
            if "plates" in e and e["plates"] not in ("barbell", "machine", "machine2", False):
                errs.append(f'{where}: plates must be "barbell", "machine", "machine2" or false')
            if "bar" in e and (isinstance(e["bar"], bool) or not isinstance(e["bar"], (int, float)) or e["bar"] < 0):
                errs.append(f"{where}: bar must be a number >= 0")
            for k in ("reps", "secs", "dist", "aim", "load", "rpe", "drops"):
                v = e.get(k)
                if isinstance(v, list) and len(v) != sets:
                    errs.append(f"{where}: {k} array has {len(v)} entries but block has {sets} sets")
    return errs


def encode(w):
    raw = json.dumps(w, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(raw) + c.flush()
    return base64.urlsafe_b64encode(z).decode("ascii").rstrip("=")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src = open(args[0], encoding="utf-8") if args and args[0] != "-" else sys.stdin
    w = json.load(src)
    errs = validate(w)
    if errs:
        print("Invalid workout:\n  " + "\n  ".join(errs), file=sys.stderr)
        sys.exit(1)
    print(SITE + "#z=" + encode(w))
    if "--json" in sys.argv:
        compact = json.dumps(w, separators=(",", ":"), ensure_ascii=False)
        print(SITE + "#j=" + urllib.parse.quote(compact, safe=""))


if __name__ == "__main__":
    main()
