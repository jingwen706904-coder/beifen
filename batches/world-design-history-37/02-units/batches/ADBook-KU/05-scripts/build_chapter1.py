# -*- coding: utf-8 -*-
"""Aggregate the seven per-section extraction files for chapter 1 into cards,
relations, figure assets and boundary candidates; validate every citation.

Input : 07-extraction/ch1/sec1..7.json   (written by section readers)
Output: 03-knowledge/units/<dir>/<slug>.md
        03-knowledge/figures/ch1.md
        04-processing/relations-ch1.md + relations-ch1.json
        07-boundary/ch1-cases.json
        reports/validation-ch1.json/.md

The script does not judge types or statements; it only resolves anchors,
de-duplicates, renders and checks.
"""
import json, os, re, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")
CH = os.path.join(BATCH, "07-extraction", "ch1")
UNITS = os.path.join(BATCH, "03-knowledge", "units")
FIG = os.path.join(BATCH, "03-knowledge", "figures")
PROC = os.path.join(BATCH, "04-processing")
BND = os.path.join(BATCH, "07-boundary")
REP = os.path.join(BATCH, "reports")
for d in (FIG, BND, REP):
    os.makedirs(d, exist_ok=True)

DIRS = {"人物": "persons", "机构": "institutions", "地点": "places", "建筑": "buildings",
        "作品": "works", "出版物": "publications", "事件": "events", "术语": "terms",
        "观念": "concepts", "工序": "procedures", "文化": "cultures"}
rules = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
active = {t["label_zh"] for t in rules["type_adaptation"] if t["applicability"] == "适用"}
MANUAL = os.path.join(os.path.dirname(BATCH), "..", "..", "..", "..", "知识蒸馏系统搭建手册(1).md")

lines = open(os.path.join(SRC, "ADB04.md"), encoding="utf-8").read().split("\n")
errors, warnings = [], []
units = {}
relations = []
figures = []
cases = []
sections = []


def ok(cite, rng):
    ln, needle = cite.get("line"), cite.get("contains", "")
    if not isinstance(ln, int) or not (rng[0] <= ln <= rng[1]):
        errors.append(f"cite line {ln} outside {rng}")
        return False
    text = lines[ln - 1]
    if needle not in text:
        errors.append(f"contains missing at L{ln}: {needle!r}")
        return False
    return True


for i in range(1, 8):
    p = os.path.join(CH, f"sec{i}.json")
    if not os.path.exists(p):
        errors.append(f"missing sec{i}.json")
        continue
    d = json.load(open(p, encoding="utf-8"))
    m = re.match(r"ADB04:(\d+)-(\d+)", d.get("range", ""))
    rng = (int(m.group(1)), int(m.group(2))) if m else (1, len(lines))
    sections.append({"file": f"sec{i}.json", "section": d.get("section", ""), "range": d.get("range", ""),
                     "units": len(d.get("units", [])), "relations": len(d.get("relations", [])),
                     "figures": len(d.get("figures", [])), "cases": len(d.get("boundary_cases", []))})
    for u in d.get("units", []):
        slug, typ = u.get("slug"), u.get("type")
        if not slug or not typ:
            errors.append(f"sec{i}: unit without slug/type")
            continue
        if typ not in active:
            errors.append(f"sec{i} {slug}: type {typ} not in active set")
            continue
        if typ not in DIRS:
            errors.append(f"sec{i} {slug}: no directory for {typ}")
            continue
        for c in u.get("desc_cite", []):
            ok(c, rng)
        for b in u.get("body", []):
            for c in b.get("cites", []):
                ok(c, rng)
        if slug in units:
            if units[slug]["type"] != typ:
                errors.append(f"slug {slug}: type conflict {units[slug]['type']} vs {typ}")
            else:
                units[slug]["body"].extend(u.get("body", []))
                units[slug]["desc_cite"].extend(u.get("desc_cite", []))
                warnings.append(f"slug {slug}: merged across sections")
        else:
            units[slug] = u
    for r in d.get("relations", []):
        e = r.get("evidence", {})
        if ok(e, rng):
            relations.append(r)
    for f in d.get("figures", []):
        cl = f.get("caption_line")
        if not isinstance(cl, int) or cl < 1 or cl > len(lines):
            errors.append(f"figure caption_line {cl} invalid")
            continue
        head_near = any(lines[k - 1].strip().startswith("#")
                        for k in range(max(1, cl - 4), cl + 1))
        if not lines[cl - 1].strip().startswith("#") and not head_near:
            warnings.append(f"figure L{cl}: no heading within 4 lines, kept as caption text")
        figures.append(f)
    for c in d.get("boundary_cases", []):
        e = c.get("evidence", {})
        ok(e, rng)
        cases.append(c)

# ---------------- cards
# 与第二步首批卡重复的对象：把本章内容并入既有卡，不另建同名卡
ALIAS = {"brandt-five-panel-screen": "brandt-screen",
         "oxyacetylene-electroplating": "oxyacetylene-plating",
         "false-space-and-anti-space": "false-space"}
merged = []


def find_card(slug):
    for dirpath, _, files in os.walk(UNITS):
        if slug + ".md" in files:
            return os.path.join(dirpath, slug + ".md")
    return None


TODAY = "2026-12-07"
made = []
for slug, u in units.items():
    if slug in ALIAS:
        target = ALIAS[slug]
        card = find_card(target)
        if not card:
            errors.append(f"alias target missing: {target}")
            continue
        txt = open(card, encoding="utf-8").read()
        block = []
        for b in u.get("body", []):
            block.append(f'**{b.get("field","")}**　{b.get("text","")} ' +
                         "".join(f'[ADB04，L{l}]' for l in sorted({c["line"] for c in b.get("cites", [])})))
            block.append("")
        ins = "\n".join(block) + "\n"
        if block and block[0] not in txt:
            txt = txt.replace("## 来源语境", ins + "## 来源语境", 1)
            open(card, "w", encoding="utf-8").write(txt)
        evp = card.replace(os.sep + "units" + os.sep, os.sep + "evidence" + os.sep)
        ev = ["", ]
        n = 0
        for b in u.get("body", []):
            for c in b.get("cites", []):
                n += 1
                ev.append(f'| evd-{target}-c1-{n:03d} | units/{os.path.basename(os.path.dirname(card))}/{target} | '
                          f'{b.get("field","").replace("|", chr(92)+"|")} | ADB04 | L{c["line"]} | '
                          f'{lines[c["line"]-1].strip().replace("|", chr(92)+"|")} | basic_fact | book_ADB04 | — |')
        if os.path.exists(evp) and f"evd-{target}-c1-" in open(evp, encoding="utf-8").read():
            pass
        else:
            open(evp, "a", encoding="utf-8").write("\n".join(ev) + "\n")
        merged.append({"chapter_slug": slug, "merged_into": target, "statements": len(u.get("body", []))})
        continue
    d = os.path.join(UNITS, DIRS[u["type"]])
    os.makedirs(d, exist_ok=True)
    by_src = {}
    for c in u.get("desc_cite", []) + [x for b in u.get("body", []) for x in b.get("cites", [])]:
        by_src.setdefault("ADB04", []).append(c["line"])
    fm = ["---", f'title: "{u["title"]}（{u.get("name_en","")}）"', f'name_en: "{u.get("name_en","")}"',
          f'type: "{u["type"]}"', "sources:", "  - doc_id: ADB04",
          '    citation: "《装饰艺术运动》第1章 装饰艺术运动的前缘要素"',
          f'    location: "{"、".join("L"+str(x) for x in sorted(set(by_src["ADB04"])))}"',
          f"created: {TODAY}", "updated:", f"  - date: {TODAY}", "    note: 第1章逐节精读建卡，附逐条引文。", "---", ""]
    md = fm + ["## 描述", "",
               f'{u.get("desc_zh","")} ' + "".join(f'[ADB04，L{l}]' for l in sorted({c["line"] for c in u.get("desc_cite", [])})),
               "", u.get("desc_en", ""), "", "## 知识主体", ""]
    for b in u.get("body", []):
        md.append(f'**{b.get("field","")}**　{b.get("text","")} ' +
                  "".join(f'[ADB04，L{l}]' for l in sorted({c["line"] for c in b.get("cites", [])})))
        md.append("")
    md += ["## 来源语境", "", "- ADB04　《装饰艺术运动》第1章 装饰艺术运动的前缘要素　"
           "[原文](../../../02-sources/ADB04.md)（" + "、".join("L" + str(x) for x in sorted(set(by_src["ADB04"]))) + "）",
           "", "## 关系", "", "见 `04-processing/relations-ch1.md`（第1章关系表）。", "",
           f'[查看逐条证据](../../evidence/{DIRS[u["type"]]}/{slug}.md)', ""]
    open(os.path.join(d, slug + ".md"), "w", encoding="utf-8").write("\n".join(md))

    ev = [f'# {u["title"]} · 证据', "",
          "| evidence_id | ku_id | field | source_id | source_span | original_quote | claim_scope | independence_group | accessed_date |",
          "|---|---|---|---|---|---|---|---|---|"]
    n = 0
    for c in u.get("desc_cite", []):
        n += 1
        ev.append(f'| evd-{slug}-{n:03d} | units/{DIRS[u["type"]]}/{slug} | 描述 | ADB04 | L{c["line"]} | '
                  f'{lines[c["line"]-1].strip().replace("|", chr(92)+"|")} | basic_fact | book_ADB04 | — |')
    for b in u.get("body", []):
        for c in b.get("cites", []):
            n += 1
            ev.append(f'| evd-{slug}-{n:03d} | units/{DIRS[u["type"]]}/{slug} | {b.get("field","").replace("|", chr(92)+"|")} | '
                      f'ADB04 | L{c["line"]} | {lines[c["line"]-1].strip().replace("|", chr(92)+"|")} | basic_fact | book_ADB04 | — |')
    os.makedirs(os.path.join(BATCH, "03-knowledge", "evidence", DIRS[u["type"]]), exist_ok=True)
    open(os.path.join(BATCH, "03-knowledge", "evidence", DIRS[u["type"]], slug + ".md"), "w",
         encoding="utf-8").write("\n".join(ev) + "\n")
    made.append({"slug": slug, "type": u["type"], "title": u["title"]})

# ---------------- relations
json.dump(relations, open(os.path.join(PROC, "relations-ch1.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
RL = ["# 第1章 知识关系（原文断言）", "",
      f"共 {len(relations)} 条；每条带原文行号与逐字引文。端点若尚无卡片，标“（无卡）”。", "",
      "| # | 主体 | 谓词 | 客体 | 证据 |", "|---:|---|---|---|---|"]
for i, r in enumerate(relations, 1):
    RL.append(f"| {i} | {r.get('subject')} | {r.get('predicate')} | {r.get('object')} | "
              f"ADB04 L{r['evidence']['line']} |")
open(os.path.join(PROC, "relations-ch1.md"), "w", encoding="utf-8").write("\n".join(RL) + "\n")

# ---------------- figures
FL = ["# 第1章 示例图资产", "", f"共 {len(figures)} 条；图注定位到标题行，关联卡可回查。", "",
      "| 图注行 | 图题 | 所示对象 | 关联卡 |", "|---|---|---|---|"]
for f in figures:
    FL.append(f"| L{f['caption_line']} | {f.get('title','')} | {f.get('object','')} | {f.get('card_slug','') or '—'} |")
open(os.path.join(FIG, "ch1.md"), "w", encoding="utf-8").write("\n".join(FL) + "\n")

# ---------------- boundary cases
json.dump(cases, open(os.path.join(BND, "ch1-cases.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ---------------- report
res = {"status": "PASS" if not errors else "FAIL",
       "sections": sections, "units": len(units), "new_cards": len(made), "merged": merged,
       "relations": len(relations),
       "figures": len(figures), "boundary_cases": len(cases),
       "errors": errors, "warnings": warnings}
json.dump(res, open(os.path.join(REP, "validation-ch1.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
L = ["# 第1章 精读校验", "", f"- 结果：**{res['status']}**",
     f"- 节 {len(sections)} / 知识元 {len(units)}（新建卡 {len(made)}，并入既有卡 {len(merged)}）/ 关系 {len(relations)} / 示例图 {len(figures)} / 边界案例 {len(cases)}",
     "", "| 节 | 范围 | 知识元 | 关系 | 图 | 边界 |", "|---|---|---:|---:|---:|---:|"]
for s in sections:
    L.append(f"| {s['section']} | {s['range']} | {s['units']} | {s['relations']} | {s['figures']} | {s['cases']} |")
L += ["", "无错误。" if not errors else "## 错误\n" + "\n".join(f"- {e}" for e in errors)]
open(os.path.join(REP, "validation-ch1.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(json.dumps({k: res[k] for k in ("status", "units", "relations", "figures", "boundary_cases", "errors")},
                 ensure_ascii=False, indent=1))
sys.exit(0 if not errors else 1)
