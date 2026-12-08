# -*- coding: utf-8 -*-
"""Step-2 builder for ADBook-KU: turn curated decisions.json into KU cards.

Agent does the semantics (type, statement, which line supports it); this script
only resolves the cited line into a verbatim quote and renders the card and the
evidence table. It never invents a value, a field name or a relation.
"""
import json, os, re, datetime

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")
UNITS = os.path.join(BATCH, "03-knowledge", "units")
EVID = os.path.join(BATCH, "03-knowledge", "evidence")
PROC = os.path.join(BATCH, "04-processing")
TODAY = datetime.date.today().isoformat()

dec = json.load(open(os.path.join(PROC, "decisions.json"), encoding="utf-8"))
rules = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
active = {t["label_zh"]: t for t in rules["type_adaptation"] if t["applicability"] == "适用"}
DIRS = {"人物": "persons", "机构": "institutions", "地点": "places", "建筑": "buildings",
        "作品": "works", "出版物": "publications", "事件": "events", "术语": "terms",
        "观念": "concepts", "工序": "procedures", "文化": "cultures"}

_cache = {}


def src_lines(src_id):
    if src_id not in _cache:
        p = os.path.join(SRC, src_id + ".md")
        _cache[src_id] = open(p, encoding="utf-8").read().split("\n")
    return _cache[src_id]


def resolve(cite):
    src_id, ln = cite.split(":")
    ln = int(ln)
    arr = src_lines(src_id)
    if ln < 1 or ln > len(arr):
        raise SystemExit(f"cite out of range {cite}")
    return {"source_id": src_id, "line": ln, "quote": arr[ln - 1].strip()}


def esc_cell(s):
    return s.replace("|", "\\|")


def type_dir(t):
    if t not in DIRS:
        raise SystemExit(f"no directory for type {t}")
    return DIRS[t]


rows_index = []
made = []
for u in dec["units"]:
    t = u["type"]
    if t not in active:
        raise SystemExit(f"{u['slug']}: type {t} is not 适用 in type-adaptation.json")
    if type_dir(t) != u["dir"]:
        raise SystemExit(f"{u['slug']}: dir {u['dir']} != {type_dir(t)}")
    d = os.path.join(UNITS, u["dir"])
    e = os.path.join(EVID, u["dir"])
    os.makedirs(d, exist_ok=True)
    os.makedirs(e, exist_ok=True)

    desc_cites = [resolve(c) for c in u["desc"]["cite"]]
    body = []
    for f in u["body"]:
        body.append((f, [resolve(c) for c in f["cite"]]))

    # ---- card
    srcs = []
    seen = []
    for r in desc_cites + [x for _, cs in body for x in cs]:
        if r["source_id"] not in seen:
            seen.append(r["source_id"])
            srcs.append(r)
    fm = ["---",
          f'title: "{u["title"]}（{u["name_en"]}）"',
          f'name_en: "{u["name_en"]}"',
          f'type: "{t}"',
          "sources:"]
    by_src = {}
    for r in desc_cites + [x for _, cs in body for x in cs]:
        by_src.setdefault(r["source_id"], []).append(r["line"])
    for sid, lines in by_src.items():
        fm.append(f"  - doc_id: {sid}")
        fm.append(f'    citation: "{dec["sources"][sid]}"')
        fm.append(f'    location: "{'、'.join('L'+str(l) for l in sorted(set(lines)))}"')
    fm += [f"created: {TODAY}", "updated:",
           f"  - date: {TODAY}", "    note: 依据本批文本建立知识元并附逐条引文。", "---", ""]

    md = fm + ["## 描述", ""]
    md.append(f'{u["desc"]["zh"]} ' + "".join(f'[{r["source_id"]}，L{r["line"]}]' for r in desc_cites))
    md.append("")
    md.append(u["desc"]["en"])
    md += ["", "## 知识主体", ""]
    for f, cs in body:
        md.append(f'**{f["field"]}**　{f["text"]} ' + "".join(f'[{r["source_id"]}，L{r["line"]}]' for r in cs))
        md.append("")
    md += ["## 来源语境", ""]
    for sid, lines in by_src.items():
        md.append(f'- {sid}　{dec["sources"][sid]}　[原文](../../../02-sources/{sid}.md)（'
                  + "、".join("L" + str(l) for l in sorted(set(lines))) + "）")
    md += ["", "## 关系", "", "本批未登记正式关系；可核对的原文断言见证据表。", "",
           f'[查看逐条证据](../../evidence/{u["dir"]}/{u["slug"]}.md)', ""]
    open(os.path.join(d, u["slug"] + ".md"), "w", encoding="utf-8").write("\n".join(md))

    # ---- evidence
    ev = [f'# {u["title"]} · 证据', "",
          "| evidence_id | ku_id | field | source_id | source_span | original_quote | claim_scope | independence_group | accessed_date |",
          "|---|---|---|---|---|---|---|---|---|"]
    n = 0
    for r in desc_cites:
        n += 1
        ev.append(f'| evd-{u["slug"]}-{n:03d} | units/{u["dir"]}/{u["slug"]} | 描述 | {r["source_id"]} | '
                  f'L{r["line"]} | {esc_cell(r["quote"])} | basic_fact | book_{r["source_id"]} | — |')
    for f, cs in body:
        for r in cs:
            n += 1
            ev.append(f'| evd-{u["slug"]}-{n:03d} | units/{u["dir"]}/{u["slug"]} | {esc_cell(f["field"])} | '
                      f'{r["source_id"]} | L{r["line"]} | {esc_cell(r["quote"])} | basic_fact | book_{r["source_id"]} | — |')
    open(os.path.join(e, u["slug"] + ".md"), "w", encoding="utf-8").write("\n".join(ev) + "\n")

    made.append({"slug": u["slug"], "type": t, "dir": u["dir"], "title": u["title"],
                 "evidence_rows": n, "sources": sorted(by_src)})
    rows_index.append((t, u["title"], u["slug"], u["dir"], n))

# ---- index by type
by_type = {}
for m in made:
    by_type.setdefault(m["type"], []).append(m)
order = [t for t in DIRS if t in by_type]
lines = ["# ADBook-KU 知识元索引", "",
         f"共 {len(made)} 张卡，覆盖 {len(by_type)} 类；证据行 "
         f"{sum(m['evidence_rows'] for m in made)} 条，全部指向 02-sources 的真实行。", ""]
for t in order:
    lines.append(f"## {t}（{len(by_type[t])}）")
    lines.append("")
    lines.append("　·　".join(f"[{m['title']}](units/{m['dir']}/{m['slug']}.md)" for m in by_type[t]))
    lines.append("")
open(os.path.join(BATCH, "03-knowledge", "UNIT-INDEX.md"), "w", encoding="utf-8").write("\n".join(lines))

# ---- by source
bysrc = {}
for m in made:
    for s in m["sources"]:
        bysrc.setdefault(s, []).append(m)
lines = ["# 按来源查卡", ""]
for s in sorted(bysrc):
    lines.append(f"## {s}　{dec['sources'][s]}")
    lines.append("")
    lines.append("　·　".join(f"[{m['title']}](../03-knowledge/units/{m['dir']}/{m['slug']}.md)" for m in bysrc[s]))
    lines.append("")
open(os.path.join(PROC, "by-source.md"), "w", encoding="utf-8").write("\n".join(lines))

# ---- gaps
lines = ["# 本批缺口与未建卡对象", "",
         "## 一、按类型未启用的类", "",
         "- 家族（边缘，仅“洛克菲勒家族”）、政治主体（边缘，法/德/纳粹政府）、文明（不适用）、档案（不适用）——见 `01-rules/type-adaptation.json`，本批未建卡。",
         "", "## 二、已识别但本批未建卡的具体对象", "",
         "以下对象在本批源码中出现且有实质陈述，但尚未建卡（不做类型判定，仅登记线索）：", "",
         "- 人物：罗维、赖特、霍夫曼、鲁赫曼、波列、罗丹、马约尔、摩尔等（人名索引 232 条）。",
         "- 建筑：帝国大厦、马赛公寓、朗香教堂、包豪斯德绍校舍、落水山庄、施特兰德皇宫大酒店等。",
         "- 作品：鲁赫曼角柜、卡地亚埃及风饰品、沙里宁银器、铃木橱柜之外的大量图注对象（全书 497 条图注）。",
         "- 事件：1931 年殖民地博览会、1925 年大英帝国展览会、1922 年图坦卡蒙墓发现、第二次世界大战。",
         "- 出版物：《时尚》《风格》《走向新建筑》。",
         "", "## 三、待核事实", "",
         "- 华懋饭店建成年代：图注 L798 记 1929 年，正文 L828 记 1932 年，两处不一致，卡内已并列并标“待核”。",
         ""]
open(os.path.join(PROC, "gaps.md"), "w", encoding="utf-8").write("\n".join(lines))

stats = {"units": len(made), "types": len(by_type), "evidence_rows": sum(m["evidence_rows"] for m in made),
         "by_type": {t: len(v) for t, v in by_type.items()}, "generated_at": TODAY}
json.dump(stats, open(os.path.join(PROC, "adaptation-stats.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps(stats, ensure_ascii=False))
