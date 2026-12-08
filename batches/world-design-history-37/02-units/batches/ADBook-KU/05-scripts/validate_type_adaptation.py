# -*- coding: utf-8 -*-
"""Validate ADBook-KU step-1 type adaptation against disk.

Checks (mechanical only; it does not judge semantics):
 1. 15 types, labels exactly the kds-15 registry labels, no extra type;
 2. every admission_test/admission_ref re-read from the manual at the cited line;
 3. every field_spec that claims stated_in_source re-read from the manual;
 4. every anchor: file exists, line in range, quote == that line (exact);
 5. coverage counts add up and match the type list;
 6. applicability values restricted to 适用/边缘/不适用.
Exit code 0 on PASS, 1 on FAIL.
"""
import json, os, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(BATCH, "..", "..", ".."))
KB = os.path.dirname(ROOT)
SRC = os.path.join(BATCH, "02-sources")
REG = os.path.join(ROOT, "01-types", "registry")

doc = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
reg = json.load(open(os.path.join(REG, "kds-15.json"), encoding="utf-8"))
reg_types = {t["label_zh"]: t for t in reg["types"]}
reg_obs = {o["label_zh"]: o for o in reg.get("type_field_observations", [])}

errors, warnings, checked = [], [], {"types": 0, "admission_refs": 0, "field_refs": 0,
                                     "anchors": 0, "coverage": 0}
ALLOWED = {"适用", "边缘", "不适用"}


def read_line(path, line):
    if not os.path.exists(path):
        return None
    arr = open(path, encoding="utf-8").read().split("\n")
    if line < 1 or line > len(arr):
        return None
    return arr[line - 1].strip()


types = doc["type_adaptation"]
if len(types) != 15:
    errors.append(f"type count {len(types)} != 15")
if {t["label_zh"] for t in types} != set(reg_types):
    errors.append("type labels do not match kds-15 registry")

for t in types:
    checked["types"] += 1
    lbl = t["label_zh"]
    if t["applicability"] not in ALLOWED:
        errors.append(f"{lbl}: bad applicability {t['applicability']}")
    if t["admission_test"] != reg_types[lbl]["admission_test"]:
        errors.append(f"{lbl}: admission_test differs from registry")
    ref = t["admission_ref"]
    if ref:
        p = os.path.join(KB, ref["path"])
        got = read_line(p, ref["line"])
        if got != ref["quote"]:
            errors.append(f"{lbl}: admission_ref quote mismatch at {ref['path']}:{ref['line']}")
        else:
            checked["admission_refs"] += 1
        if ref["quote"] != reg_types[lbl]["source_refs"][0]["quote"]:
            errors.append(f"{lbl}: admission_ref not the registry line")

    fs = t["field_spec"]
    if fs["status"] == "stated_in_source":
        obs = reg_obs.get(lbl)
        if not obs:
            errors.append(f"{lbl}: claims field spec but registry has none")
        else:
            if str(fs["field_count"]) != obs["field_count"]:
                errors.append(f"{lbl}: field_count {fs['field_count']} != registry {obs['field_count']}")
            if fs["core_fields"] != obs["core_fields"]:
                errors.append(f"{lbl}: core_fields differ from registry")
            got = read_line(os.path.join(KB, fs["ref"]["path"]), fs["ref"]["line"])
            if got != fs["ref"]["quote"]:
                errors.append(f"{lbl}: field ref quote mismatch")
            else:
                checked["field_refs"] += 1

    for a in t["anchors"]:
        checked["anchors"] += 1
        p = os.path.join(SRC, a["file"])
        if not os.path.exists(p):
            errors.append(f"{lbl}: missing source {a['file']}")
            continue
        got = read_line(p, a["line"])
        if got != a["quote"]:
            errors.append(f"{lbl}: anchor mismatch {a['file']}:{a['line']}")
        if not a["quote"]:
            errors.append(f"{lbl}: empty quote {a['file']}:{a['line']}")

cov = doc["coverage"]
counts = {"适用": 0, "边缘": 0, "不适用": 0}
for t in types:
    counts[t["applicability"]] += 1
checked["coverage"] = 1
for k, v in counts.items():
    if cov.get(k) != v:
        errors.append(f"coverage {k}: {cov.get(k)} != {v}")
if cov["total_types"] != len(types):
    errors.append("coverage.total_types mismatch")
for k in ("active_labels", "marginal_labels", "na_labels"):
    pass

# N/A types must not carry supporting anchors
for t in types:
    if t["applicability"] == "不适用" and any(a.get("kind", "support") == "support" for a in t["anchors"]):
        warnings.append(f"{t['label_zh']}: 不适用 but has supporting anchors (expected counter-examples only)")
    if t["applicability"] == "适用" and any(a.get("kind") == "counter" for a in t["anchors"]):
        warnings.append(f"{t['label_zh']}: 适用 but has counter anchors (check wording)")

result = {
    "status": "PASS" if not errors else "FAIL",
    "checked": checked,
    "errors": errors,
    "warnings": warnings,
    "coverage": counts,
    "note": "机械校验：只复现行号与原文，不判断某对象是否真的属于某类，也不判断边界规则是否合理。",
}
with open(os.path.join(BATCH, "04-processing", "validation-types.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

lines = ["# ADBook-KU 类型适配校验", "",
         f"- 结果：**{result['status']}**",
         f"- 类型 {checked['types']}/15，准入引用 {checked['admission_refs']}，字段引用 {checked['field_refs']}，"
         f"原文锚点 {checked['anchors']}",
         f"- 覆盖：适用 {counts['适用']} / 边缘 {counts['边缘']} / 不适用 {counts['不适用']}", ""]
if errors:
    lines.append("## 错误")
    lines += [f"- {e}" for e in errors]
else:
    lines.append("无错误。")
if warnings:
    lines += ["", "## 提示"] + [f"- {w}" for w in warnings]
open(os.path.join(BATCH, "04-processing", "validation-types.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(json.dumps({k: v for k, v in result.items() if k != "note"}, ensure_ascii=False, indent=1))
sys.exit(0 if not errors else 1)
