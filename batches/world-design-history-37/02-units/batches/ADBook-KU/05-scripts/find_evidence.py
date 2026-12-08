# -*- coding: utf-8 -*-
"""Ad-hoc evidence lookup: for each query term, print up to N hits with file:line and the line."""
import os, re, sys, json

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")
terms = sys.argv[1:]
LIMIT = 4
for t in terms:
    print("=" * 8, t)
    n = 0
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith(".md"):
            continue
        lines = open(os.path.join(SRC, fn), encoding="utf-8").read().split("\n")
        for i, ln in enumerate(lines, 1):
            if t in ln:
                s = ln.strip()
                if not s or s.startswith("!["):
                    continue
                print(f"  {fn}:{i}: {s[:220]}")
                n += 1
                if n >= LIMIT:
                    break
        if n >= LIMIT:
            break
