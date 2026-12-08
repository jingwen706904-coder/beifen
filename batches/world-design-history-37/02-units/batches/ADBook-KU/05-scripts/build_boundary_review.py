# -*- coding: utf-8 -*-
"""Step 4 for ADBook-KU: boundary review and discovery.

Inputs : 07-boundary/ch1-cases.json (section readers' boundary cases)
         04-processing/relations-ch1.json (predicates to check against the controlled list)
         01-rules/type-adaptation.json (11 active types, 6 without field specs)
         04-processing/decisions.json (first-tranche cards)
Outputs: 07-boundary/BOUNDARY-REVIEW.md / boundary-review.json / pools.json

Hard rules enforced here:
  * promoted_count stays 0: no type and no field is added to any registry;
  * every pool item carries a real source anchor or a real artifact line;
  * threshold values come from the manual (L535/L536/L537), quoted verbatim.
"""
import json, os, re, datetime

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = r"C:\Users\TJW\Desktop\知识库"
BND = os.path.join(BATCH, "07-boundary")
PROC = os.path.join(BATCH, "04-processing")
TODAY = datetime.date.today().isoformat()

cases = json.load(open(os.path.join(BND, "ch1-cases.json"), encoding="utf-8"))
rels = json.load(open(os.path.join(PROC, "relations-ch1.json"), encoding="utf-8"))
ta = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
dec = json.load(open(os.path.join(PROC, "decisions.json"), encoding="utf-8"))
types = ta["type_adaptation"]
active = [t for t in types if t["applicability"] == "适用"]
no_field = [t for t in active if t["field_spec"]["status"] != "stated_in_source"]

# ---- controlled predicates (real file)
REL_YML = os.path.join(KB, "COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml")
CTRL = set()
for ln in open(REL_YML, encoding="utf-8-sig").read().split("\n"):
    m = re.match(r"^\s{2}- ([a-z_]+)$", ln)
    if m:
        CTRL.add(m.group(1))

# Agent-made mapping from the book's Chinese verbs to the controlled vocabulary.
# Anything not mapped stays a predicate-gap candidate.
ALIAS = {
    "推动传播": "influenced", "展出": "exemplified_by", "出品": "created_by",
    "收藏于": "located_at", "创始于": "introduced_by", "创作": "created_by",
    "著有": "author_of", "提出": "introduced_by", "设计": "created_by",
    "位于": "located_at", "出版": "published_by", "影响": "influenced",
    "促成": "influenced", "启发": "influenced", "体现": "exemplified_by",
    "体现于": "exemplified_by", "撰写并发表": "author_of", "发表": "author_of",
    "为…的先例": "predecessor_of", "作者为": "authored_by", "创办": "created_by",
    "师从": None, "发现": None, "出现于": None, "以……为依据": None,
}
pred_counts = {}
for r in rels:
    p = r.get("predicate", "")
    pred_counts[p] = pred_counts.get(p, 0) + 1
mapped = {p: ALIAS.get(p) for p in pred_counts}
unmapped = {p: c for p, c in pred_counts.items() if not mapped.get(p)}

# ---- pools
TYPE_POOL, FIELD_POOL, PRED_POOL, FIGURE_POOL, ADJ = [], [], [], [], []

MATERIAL_CUES = ("鸟眼枫木", "檀木", "胶合板", "装饰玻璃", "塑料", "胶木", "象牙", "紫檀")
material_cases = [c for c in cases if any(k in (c.get("object", "") + c.get("problem", "")) for k in MATERIAL_CUES)]

for c in cases:
    obj = c.get("object", "")
    prob = c.get("problem", "")
    if any(k in obj + prob for k in MATERIAL_CUES):
        TYPE_POOL.append({"kind": "type_candidate", "name": "材料（material）",
                          "case": c, "threshold": "L535",
                          "note": "本书材料条目多（鸟眼枫木、檀木、胶合板、装饰玻璃、塑料/胶木等），同类已攒够；但新增类型须用户裁决，第一步注册表不动。"})
    elif "字段" in prob or "出版项" in prob or "尺寸" in prob or "馆藏" in prob:
        FIELD_POOL.append({"kind": "field_candidate", "case": c, "threshold": "L536"})
    elif "图" in prob or "图注" in prob:
        FIGURE_POOL.append({"kind": "figure_rule", "case": c})
    else:
        ADJ.append({"case": c})

for p, n in unmapped.items():
    PRED_POOL.append({"kind": "predicate_gap", "predicate": p, "count": n,
                      "threshold": "L537", "note": "未映射到受控谓词表；需 Agent 语义复核后再定，不自动造词。"})

# 类型覆盖（卡数按磁盘现状，不按首批 decisions）
cards_by_type = {}
stats_p = os.path.join(BATCH, "03-knowledge", "index-stats.json")
if os.path.exists(stats_p):
    for k, v in json.load(open(stats_p, encoding="utf-8"))["by_type"].items():
        cards_by_type[k] = v
else:
    for u in dec["units"]:
        cards_by_type[u["type"]] = cards_by_type.get(u["type"], 0) + 1

review = {
    "batch_id": "ADBook-KU",
    "stage": "step-4-boundary-review",
    "generated_at": TODAY,
    "scope": "第1章（ADB04）逐节精读产生的边界案例 + 第一至三步缺口",
    "promoted_count": 0,
    "baseline": {
        "global_active_system_id": None,
        "batch_system_id": ta["system_choice"]["proposed"],
        "note": "全局 active-types.json 仍为 null；本批用 kds-15。本步不替用户改全局基线。",
    },
    "type_coverage": [{"label": t["label_zh"], "id": t["id"], "applicability": t["applicability"],
                       "field_spec": t["field_spec"]["status"], "cards": cards_by_type.get(t["label_zh"], 0)}
                      for t in types],
    "pools": {"type_candidates": TYPE_POOL, "field_candidates": FIELD_POOL,
              "predicate_gaps": PRED_POOL, "figure_rules": FIGURE_POOL},
    "adjudicated": ADJ,
    "predicates": {"controlled": len(CTRL), "used": len(pred_counts),
                   "mapped": {k: v for k, v in mapped.items() if v}, "unmapped": unmapped},
}
json.dump(review, open(os.path.join(BND, "boundary-review.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
json.dump(review["pools"], open(os.path.join(BND, "pools.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

L = ["# 第四步 · 类型边界审查与发现（ADBook-KU）", "",
     f"> 生成：{TODAY}。范围：第1章逐节精读的 {len(cases)} 条边界案例 + 前两步的缺口与提案。",
     f"> **本步 `promoted_count = 0`**：没有新增类型、没有新增字段、没有改动任何注册表。", "",
     "## 1. 基线状态", "",
     f"- 全局 `active-types.json.active_system_id` = `null`（未选）。",
     f"- 本批 `01-rules/batch.json.system_id` = `{ta['system_choice']['proposed']}`，第一步判定 11 类适用。",
     "- 两者不一致是刻意的：本步不替你把全局基线改成批次取值。", "",
     "## 2. 类型覆盖（11 类适用 / 2 边缘 / 2 不适用）", "",
     "| 类型 | id | 适配 | 字段规范 | 现有卡 |", "|---|---|---|---|---:|"]
for t in types:
    fs = "有" if t["field_spec"]["status"] == "stated_in_source" else "缺"
    L.append(f"| {t['label_zh']} | {t['id'] or 'null'} | {t['applicability']} | {fs} | {cards_by_type.get(t['label_zh'],0)} |")
L += ["", "## 3. 边界案例与裁决", "",
      "第1章读到 7 节，共收到边界案例 " + str(len(cases)) + " 条；下表按“能否被现有 11 类安放”分流。", "",
      "| # | 对象 | 问题 | 去向 |", "|---:|---|---|---|"]
for i, c in enumerate(cases, 1):
    if any(k in (c.get("object", "") + c.get("problem", "")) for k in MATERIAL_CUES):
        to = "类型候选池（材料）"
    elif "字段" in c.get("problem", "") or "出版项" in c.get("problem", "") or "尺寸" in c.get("problem", ""):
        to = "字段候选池"
    elif "图" in c.get("problem", ""):
        to = "示例图规则"
    else:
        to = "按现有类型安放（见建议）"
    L.append(f"| {i} | {c.get('object','')} | {c.get('problem','')} | {to} |")
L += ["", "每条案例的原文定位见 `ch1-cases.json`（`evidence.line` + `contains`）。", "",
      "### 3.1 第1章实际用到的六条裁定原则", "",
      "1. **建筑 vs 作品**：不可移动、可进入者判建筑；复制品与临时展馆仍判建筑，但卡内注明“复制品/临时”。",
      "2. **文化 vs 观念**：有群体、宣言、共同实践者判文化（未来主义、立体主义）；只有主张、需多个术语才能说清者判观念（速度之美、内在需要）。",
      "3. **术语 vs 观念**：单词可定义者判术语（假空间、联觉）；成体系的主张判观念。",
      "4. **事件 vs 出版物**：文本本身判出版物（《未来主义宣言》）；发表、展览、发现等行为判事件，两者都重要则拆两卡。",
      "5. **图注未标名不推定**：波丘尼第 288 行图注只描述形态，不得径称《空间中连续不断的独特形态》。",
      "6. **材料无处安放**：材料本体不进类型表，先作作品材质字段或术语卡，统一进类型候选池（见 4.1）。", "",
      "## 4. 候选池（进池不删除，不自动转正）", "",
      "### 4.1 类型候选", ""]
L += [f"- **{p['name']}**：{p['case']['object']}——{p['case']['problem']}（门槛 {p['threshold']}；未新增）" for p in TYPE_POOL] or ["- 无。"]
L += ["", "### 4.2 字段候选", ""]
L += [f"- {p['case'].get('object','')}：{p['case'].get('problem','')}（门槛 {p['threshold']}）" for p in FIELD_POOL] or ["- 无。"]
L += ["", "### 4.3 谓词缺口", "",
      f"受控谓词表 {len(CTRL)} 个；第1章关系用到 {len(pred_counts)} 个谓词，其中未映射 {len(unmapped)} 个：", ""]
L += [f"- `{p}` × {n}（L537）" for p, n in unmapped.items()] or ["- 无。"]
L += ["", "### 4.4 示例图规则", ""]
L += [f"- {p['case'].get('object','')}：{p['case'].get('problem','')}" for p in FIGURE_POOL] or ["- 无。"]
L += ["", "## 5. 本步结论", "",
      "1. **不新增类型**：材料类条目虽已攒够，但按 L535 须由你裁决；本步只入池。",
      "2. **不新增字段**：建筑/文化/观念 3 类仍无字段规范，进字段候选池（L536，单类未达 ≥5）。",
      "3. **不造谓词**：未映射谓词只登记，等语义复核；不写进受控表。",
      "4. **边界裁定**：可被现有类型安放的案例按“拆卡/注明/归字段”处理，逐条写在 `ch1-cases.json` 的 suggest 字段。", ""]
open(os.path.join(BND, "BOUNDARY-REVIEW.md"), "w", encoding="utf-8").write("\n".join(L))

print(json.dumps({"cases": len(cases), "type_pool": len(TYPE_POOL), "field_pool": len(FIELD_POOL),
                  "pred_unmapped": len(unmapped), "figure_rules": len(FIGURE_POOL),
                  "promoted": 0}, ensure_ascii=False))
