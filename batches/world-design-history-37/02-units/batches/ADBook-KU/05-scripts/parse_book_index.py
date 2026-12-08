# -*- coding: utf-8 -*-
"""Parse the book's own back-matter indexes (name index + illustration index tables)."""
import json, os, re

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(BATCH, "02-sources", "ADB10.md")
lines = open(P, encoding="utf-8").read().split("\n")

first_table = next(i for i, l in enumerate(lines, 1) if l.strip().startswith("<table"))
print("first table line:", first_table, "total lines:", len(lines))

NAME_RE = re.compile(r"^(?:[IVX]+\s+|\d{1,3}\s+)?([A-Z][A-Za-zÀ-ÿ'’.\-]+(?:\s+[A-Z][A-Za-zÀ-ÿ'’.\-]+)*),\s*(.+)$")
names = []
for i in range(1, first_table):
    m = NAME_RE.match(lines[i - 1].strip())
    if m:
        names.append({"name": m.group(1), "given": m.group(2).strip(), "line": i})
print("name-index entries:", len(names), "unique:", len({n['name'] for n in names}))
print("sample:", [n["name"] for n in names[:10]], names[-1] if names else None)

# illustration tables
rows = []
for i, ln in enumerate(lines, 1):
    if not ln.strip().startswith("<table"):
        continue
    text = ln
    if "</table>" not in text:
        j = i
        while j < len(lines) and "</table>" not in text:
            text += lines[j]
            j += 1
    for tr in re.findall(r"<tr>(.*?)</tr>", text, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).replace("&#x27;", "'").strip()
                 for c in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        if cells:
            rows.append({"cells": cells, "line": i})
print("table rows:", len(rows))
for r in rows[:8]:
    print("  ", r["cells"], "L", r["line"])

out = {"name_index": names, "illustration_rows": rows,
       "counts": {"names": len(names), "unique_latin_names": len({n['name'] for n in names}),
                  "illustration_rows": len(rows)}}
with open(os.path.join(BATCH, "04-processing", "book-index.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
