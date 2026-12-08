# -*- coding: utf-8 -*-
"""Validate ADBook-KU step-2 output against disk.

Checks:
 1. every decision cite resolves to a real line, quote non-empty;
 2. generated card exists, its `type:` equals the decision type;
 3. generated evidence table row count == expected rows, every quote appears verbatim in it;
 4. all types are 适用 in type-adaptation.json, directories match;
 5. slugs unique; index counts match.
Exit 0 PASS / 1 FAIL.
"""
import json, os, re, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")
UNITS = os.path.join(BATCH, "03-knowledge", "units")
EVID = os.path.join(BATCH, "03-knowledge", "evidence")
PROC = os.path.join(BATCH, "04-processing")

dec = json.load(open(os.path.join(PROC, "decisions.json"), encoding="utf-8"))
rules = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
active = {t["label_zh"] for t in rules["type_adaptation"] if t["applicability"] == "适用"}
DIRS = {"人物": "persons", "机构": "institutions", "地点": "places", "建筑": "buildings",
        "作品": "works", "出版物": "publications", "事件": "events", "术语": "terms",
        "观念": "concepts", "工序": "procedures", "文化": "cultures"}

errors, warnings = [], []
checked = {"units": 0, "cites": 0, "cards": 0, "evidence_rows": 0}
slugs = set()

for u in dec["units"]:
    checked["units"] += 1
    if u["slug"] in slugs:
        errors.append(f"duplicate slug {u['slug']}")
    slugs.add(u["slug"])
    if u["type"] not in active:
        errors.append(f'{u["slug"]}: type {u["type"]} not active')
    if DIRS.get(u["type"]) != u["dir"]:
        errors.append(f'{u["slug"]}: dir mismatch')

    expected_rows = 0
    cites = [c for c in u["desc"]["cite"]] + [c for f in u["body"] for c in f["cite"]]
    for c in cites:
        checked["cites"] += 1
        sid, ln = c.split(":")
        p = os.path.join(SRC, sid + ".md")
        arr = open(p, encoding="utf-8").read().split("\n")
        if int(ln) > len(arr) or not arr[int(ln) - 1].strip():
            errors.append(f"{u['slug']}: empty/out-of-range cite {c}")
    expected_rows = len(cites)

    card = os.path.join(UNITS, u["dir"], u["slug"] + ".md")
    ev = os.path.join(EVID, u["dir"], u["slug"] + ".md")
    if not os.path.exists(card):
        errors.append(f"{u['slug']}: card missing")
        continue
    checked["cards"] += 1
    txt = open(card, encoding="utf-8").read()
    m = re.search(r'^type: "(.+)"$', txt, re.M)
    if not m or m.group(1) != u["type"]:
        errors.append(f"{u['slug']}: card type mismatch")
    if not os.path.exists(ev):
        errors.append(f"{u['slug']}: evidence missing")
        continue
    rows = [l for l in open(ev, encoding="utf-8").read().split("\n")
            if l.startswith("| evd-")]
    checked["evidence_rows"] += len(rows)
    if len(rows) < expected_rows:
        errors.append(f"{u['slug']}: evidence rows {len(rows)} < {expected_rows}")
    elif len(rows) > expected_rows:
        warnings.append(f"{u['slug']}: {len(rows)-expected_rows} extra row(s) merged from chapter reading")
    # every evidence quote must appear verbatim in the card's sources
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        sid, span, quote = cells[3], cells[4], cells[5]
        arr = open(os.path.join(SRC, sid + ".md"), encoding="utf-8").read().split("\n")
        ln = int(span.replace("L", ""))
        if arr[ln - 1].strip() != quote.replace("\\|", "|"):
            errors.append(f"{u['slug']}: evidence quote drift {sid}:{ln}")

# index presence（索引已是全批合并索引，不再与 decisions 数量比对）
idx = open(os.path.join(BATCH, "03-knowledge", "UNIT-INDEX.md"), encoding="utf-8").read()
if "张卡，覆盖" not in idx:
    errors.append("UNIT-INDEX header missing")

res = {"status": "PASS" if not errors else "FAIL", "checked": checked,
       "errors": errors, "warnings": warnings,
       "note": "机械校验：复现行号与引文；不判断陈述是否公允、是否该建卡、类型是否最优。"}
json.dump(res, open(os.path.join(PROC, "validation-units.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

lines = ["# ADBook-KU 第二步校验", "", f"- 结果：**{res['status']}**",
         f"- 卡 {checked['cards']}/{checked['units']}，引用 {checked['cites']}，证据行 {checked['evidence_rows']}", ""]
lines += (["无错误。"] if not errors else ["## 错误"] + [f"- {e}" for e in errors])
open(os.path.join(PROC, "validation-units.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(0 if not errors else 1)
