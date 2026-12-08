# -*- coding: utf-8 -*-
"""Print full source lines for a list of file:line picks (Agent reading aid)."""
import os, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")
picks = sys.argv[1:]
cache = {}
for p in picks:
    fn, ln = p.split(":")
    if not fn.endswith(".md"):
        fn += ".md"
    ln = int(ln)
    if fn not in cache:
        cache[fn] = open(os.path.join(SRC, fn), encoding="utf-8").read().split("\n")
    print(f"----- {fn}:{ln}")
    print(cache[fn][ln - 1].strip())
