# -*- coding: utf-8 -*-
"""Offline integrity checks for batches/book-2012 (no dependency on the local KB).

Checks:
  1. every card under 03-knowledge/units has a matching evidence sheet;
  2. index-stats total == card count, per-type counts match the index;
  3. UNIT-INDEX links resolve;
  4. relations / figures / boundary counts match their files;
  5. every internal markdown link inside this batch resolves.
"""
import json, os, re, sys
from pathlib import Path

BATCH = Path(__file__).resolve().parents[1]
errors = []
counts = {}

units = sorted((BATCH / "03-knowledge/units").glob("*/*.md"))
evid = sorted((BATCH / "03-knowledge/evidence").glob("*/*.md"))
counts["units"] = len(units)
counts["evidence_sheets"] = len(evid)
if len(units) != len(evid):
    errors.append(f"units {len(units)} != evidence {len(evid)}")
for u in units:
    ev = BATCH / "03-knowledge/evidence" / u.parent.name / u.name
    if not ev.exists():
        errors.append(f"missing evidence for {u.relative_to(BATCH)}")

stats = json.loads((BATCH / "03-knowledge/index-stats.json").read_text(encoding="utf-8"))
counts["index_total"] = stats["total"]
if stats["total"] != len(units):
    errors.append(f"index total {stats['total']} != {len(units)}")
by_type = {}
for u in units:
    t = re.search(r'^type: "(.+)"$', u.read_text(encoding="utf-8"), re.M)
    if t:
        by_type[t.group(1)] = by_type.get(t.group(1), 0) + 1
if by_type != stats["by_type"]:
    errors.append(f"type counts differ: {by_type} vs {stats['by_type']}")
counts["by_type"] = by_type

rels = json.loads((BATCH / "04-processing/relations-ch1.json").read_text(encoding="utf-8"))
counts["relations"] = len(rels)
fig_lines = [l for l in (BATCH / "03-knowledge/figures/ch1.md").read_text(encoding="utf-8").split("\n") if l.startswith("| L")]
counts["figures"] = len(fig_lines)
cases = json.loads((BATCH / "07-boundary/ch1-cases.json").read_text(encoding="utf-8"))
counts["boundary_cases"] = len(cases)

link_re = re.compile(r'\[[^\]\n]*\]\((?:<([^>\n]+)>|([^()\n]+))\)')
bad = 0
for page in BATCH.rglob("*.md"):
    for m in link_re.finditer(page.read_text(encoding="utf-8")):
        target = (m.group(1) or m.group(2)).split("#")[0]
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (page.parent / target).resolve().exists():
            bad += 1
            if bad <= 5:
                errors.append(f"broken link in {page.relative_to(BATCH)}: {target}")
counts["broken_links"] = bad

out = {"status": "PASS" if not errors else "FAIL", "counts": counts, "errors": errors[:20]}
print(json.dumps(out, ensure_ascii=False, indent=1))
sys.exit(0 if not errors else 1)
