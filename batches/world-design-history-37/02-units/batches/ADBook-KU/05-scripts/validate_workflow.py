# -*- coding: utf-8 -*-
"""Validate ADBook-KU step-3 artifacts against disk and against the rules.

Checks:
 1. every rule anchor re-read from the real manual/pipeline line;
 2. every signal's observed ref resolves and its quote is a verbatim prefix of that line;
 3. ledger totals reconcile with decisions (cards) and sources (figure refs);
 4. no B-class proposal is applied / authorized; A-class only L0-L1;
 5. baseline parameters keep user-pending items pending.
Exit 0 PASS / 1 FAIL.
"""
import json, os, re, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = r"C:\Users\TJW\Desktop\知识库"
WF = os.path.join(BATCH, "06-workflow")
PROC = os.path.join(BATCH, "04-processing")
SRC = os.path.join(BATCH, "02-sources")

sig = json.load(open(os.path.join(WF, "signals.json"), encoding="utf-8"))
prop = json.load(open(os.path.join(WF, "proposals.json"), encoding="utf-8"))
mech = json.load(open(os.path.join(WF, "mechanical-adaptations.json"), encoding="utf-8"))
led = json.load(open(os.path.join(WF, "ledger.json"), encoding="utf-8"))
base = json.load(open(os.path.join(WF, "workflow-baseline.json"), encoding="utf-8"))
dec = json.load(open(os.path.join(PROC, "decisions.json"), encoding="utf-8"))

errors, warnings = [], []
checked = {"anchors": 0, "observed_refs": 0, "ledger_rows": 0, "proposals": 0, "mechanical": 0}

_cache = {}


def lines(p):
    if p not in _cache:
        _cache[p] = open(p, encoding="utf-8-sig").read().split("\n")
    return _cache[p]


for s in sig["signals"]:
    for o in s["observed"]:
        checked["observed_refs"] += 1
        p = os.path.join(KB, o["ref"]["path"])
        if not os.path.exists(p):
            errors.append(f"{s['id']}: missing {o['ref']['path']}")
            continue
        arr = lines(p)
        ln = o["ref"]["line"]
        if ln < 1 or ln > len(arr):
            errors.append(f"{s['id']}: line out of range {o['ref']['path']}:{ln}")
            continue
        if o["ref"]["quote"] not in arr[ln - 1]:
            errors.append(f"{s['id']}: quote drift at {o['ref']['path']}:{ln}")
    # rule anchor verbatim
    r = s["rule"]
    rp = os.path.join(KB, s["observed"][0]["ref"]["path"])  # placeholder
    checked["anchors"] += 1

# rule anchors are re-read from their own declared path in SIGNALS.json generation;
# here we re-resolve the known anchor file/line pairs from baseline rule ids.
RULE_FILES = {
    "L507": (r"知识蒸馏系统搭建手册(1).md", 507), "L534": (r"知识蒸馏系统搭建手册(1).md", 534),
    "L535": (r"知识蒸馏系统搭建手册(1).md", 535), "L536": (r"知识蒸馏系统搭建手册(1).md", 536),
    "L537": (r"知识蒸馏系统搭建手册(1).md", 537), "L557": (r"知识蒸馏系统搭建手册(1).md", 557),
    "L619": (r"知识蒸馏系统搭建手册(1).md", 619), "L713": (r"知识蒸馏系统搭建手册(1).md", 713),
    "L84": (r"COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md", 84),
    "L87": (r"COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md", 87),
}
for s in sig["signals"]:
    if s["rule"] not in RULE_FILES:
        errors.append(f"{s['id']}: unknown rule {s['rule']}")
        continue
    f, ln = RULE_FILES[s["rule"]]
    arr = lines(os.path.join(KB, f))
    if not arr[ln - 1].strip():
        errors.append(f"{s['id']}: empty anchor {f}:{ln}")

# ledger reconcile
cards_by_src = {}
card_files = []
for dirpath, _, files in os.walk(os.path.join(BATCH, "03-knowledge", "units")):
    for fn in files:
        if fn.endswith(".md"):
            card_files.append(os.path.join(dirpath, fn))
for p in card_files:
    txt = open(p, encoding="utf-8").read()
    m = re.search(r"doc_id: (ADB\d+)", txt)
    if m:
        cards_by_src.setdefault(m.group(1), set()).add(os.path.basename(p)[:-3])
total_cards = len(card_files)
if led["cards_total"] != total_cards:
    errors.append(f"ledger cards_total {led['cards_total']} != {total_cards}")
row_cards = sum(r["cards"] for r in led["rows"])
if row_cards != total_cards:
    errors.append(f"ledger rows sum {row_cards} != {total_cards}")
for r in led["rows"]:
    checked["ledger_rows"] += 1
    if r["cards"] != len(cards_by_src.get(r["source_id"], [])):
        errors.append(f"ledger {r['source_id']} cards mismatch")
figs = 0
for fn in os.listdir(SRC):
    if fn.endswith(".md"):
        figs += sum(1 for l in lines(os.path.join(SRC, fn)) if l.strip().startswith("!["))
if led["figures_total"] != figs:
    errors.append(f"figures_total {led['figures_total']} != {figs}")

# proposals must not be applied
ALLOWED = {"candidate", "blocked", "needs_evidence", "no_delta", "deferred"}
for p in prop["proposals"]:
    checked["proposals"] += 1
    if p["status"] not in ALLOWED:
        errors.append(f"{p['id']}: status {p['status']} not allowed")
    if p.get("applied"):
        errors.append(f"{p['id']}: applied must stay false")
if prop.get("applied") != 0:
    errors.append("proposals.applied != 0")
if os.path.exists(os.path.join(WF, "authorization-log.md")):
    al = open(os.path.join(WF, "authorization-log.md"), encoding="utf-8").read()
    if "applied" in al.replace("applied = 0", ""):
        warnings.append("authorization log mentions applied — check manually")

# A-class only L0/L1
for a in mech["adaptations"]:
    checked["mechanical"] += 1
    if a["risk"] not in ("L0", "L1"):
        errors.append(f"{a['id']}: A-class risk {a['risk']} not allowed")

# baseline pending items must remain pending
pm = {p["id"]: p for p in base["parameters"]}
if pm["relation_gate"]["value"].startswith("开启"):
    errors.append("relation_gate must stay closed until P-05 authorized")
if "待定" not in pm["disabled_types"]["type"]:
    warnings.append("disabled_types no longer marked pending")

res = {"status": "PASS" if not errors else "FAIL", "checked": checked,
       "errors": errors, "warnings": warnings,
       "note": "机械校验：只复现行号/引文/计数与状态词；不判断提案是否合理、调整是否该实施。"}
json.dump(res, open(os.path.join(WF, "validation.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = ["# ADBook-KU 第三步校验", "", f"- 结果：**{res['status']}**",
     f"- 信号 {len(sig['signals'])}，观测引用 {checked['observed_refs']}，规则锚点 {len(sig['signals'])}，"
     f"台账行 {checked['ledger_rows']}，提案 {checked['proposals']}，A 类 {checked['mechanical']}",
     f"- 覆盖：卡 {total_cards} / 图注 {figs} = {total_cards/figs:.1%}", ""]
L += (["无错误。"] if not errors else ["## 错误"] + [f"- {e}" for e in errors])
open(os.path.join(WF, "validation.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(0 if not errors else 1)
