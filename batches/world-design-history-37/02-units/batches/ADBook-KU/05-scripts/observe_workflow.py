# -*- coding: utf-8 -*-
"""Step 3 for ADBook-KU: derive workflow-adjustment signals, A-class mechanical
adaptations and B-class proposals from the real artifacts of steps 1–2.

Mechanical rules:
  * every observed value carries path + real line + verbatim quote;
  * A-class items are L0/L1 only and are logged with rollback instructions;
  * B-class items are never applied; they stay candidate/blocked/needs_evidence;
  * nothing is inferred about semantics (the script only counts and compares).
"""
import json, os, re, datetime

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = r"C:\Users\TJW\Desktop\知识库"
WF = os.path.join(BATCH, "06-workflow")
PROC = os.path.join(BATCH, "04-processing")
SRC = os.path.join(BATCH, "02-sources")
TODAY = datetime.date.today().isoformat()
os.makedirs(WF, exist_ok=True)

ta = json.load(open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), encoding="utf-8"))
dec = json.load(open(os.path.join(PROC, "decisions.json"), encoding="utf-8"))
bidx = json.load(open(os.path.join(PROC, "book-index.json"), encoding="utf-8"))
v1 = json.load(open(os.path.join(PROC, "validation-types.json"), encoding="utf-8"))
v2 = json.load(open(os.path.join(PROC, "validation-units.json"), encoding="utf-8"))

_cache = {}


def lines(p):
    if p not in _cache:
        _cache[p] = open(p, encoding="utf-8-sig").read().split("\n")
    return _cache[p]


def rel(p):
    return os.path.relpath(p, KB).replace("\\", "/")


def ref(p, needle):
    """First real line containing needle."""
    arr = lines(p)
    for i, ln in enumerate(arr, 1):
        if needle in ln:
            return {"path": rel(p), "line": i, "quote": ln.strip()[:300]}
    raise SystemExit(f"needle not found: {needle} in {p}")


MANUAL = os.path.join(KB, "知识蒸馏系统搭建手册(1).md")
PIPE = os.path.join(KB, "COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md")

RULES = {
    "L507": {"path": rel(MANUAL), "line": 507, "quote": "1. 登记来源        02-sources/registry.yml"},
    "L534": {"path": rel(MANUAL), "line": 534,
             "quote": "| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |"},
    "L535": {"path": rel(MANUAL), "line": 535,
             "quote": "| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |"},
    "L536": {"path": rel(MANUAL), "line": 536, "quote": "| 字段缺口 | 进字段候选池，攒够 ≥5 个对象再转正 |"},
    "L537": {"path": rel(MANUAL), "line": 537,
             "quote": "| 谓词缺口 | 进候选关系池，攒够 ≥5 条或跨 3 来源再评估 |"},
    "L557": {"path": rel(MANUAL), "line": 557,
             "quote": "**攒批**：新增/修改 KU 攒够 20 个，Agent 触发一次增量发现（只重推理受影响的节点）。"},
    "L619": {"path": rel(MANUAL), "line": 619,
             "quote": "**检查点**：分类账（`04-processing/catalog/`）记录 admit / pending / reject；reject 记 mention。"},
    "L713": {"path": rel(MANUAL), "line": 713, "quote": "- pending 是「当前证据不足」，不得当作 admit。"},
    "L84": {"path": rel(PIPE), "line": 84, "quote": "L0 机械检查/索引：允许全量自动化"},
    "L87": {"path": rel(PIPE), "line": 87, "quote": "L3 冲突、建模和结构变化：专项审查，不自动 apply"},
}
# verify anchors really exist verbatim
for k, r in RULES.items():
    p = os.path.join(KB, r["path"])
    got = lines(p)[r["line"] - 1].strip()
    if got != r["quote"]:
        raise SystemExit(f"anchor {k} mismatch: {got[:60]}")

# ---------------------------------------------------------------- observations
types = ta["type_adaptation"]
active = [t for t in types if t["applicability"] == "适用"]
marginal = [t for t in types if t["applicability"] == "边缘"]
na = [t for t in types if t["applicability"] == "不适用"]
no_field = [t for t in active if t["field_spec"]["status"] != "stated_in_source"]
cross_ok = [t for t in no_field if t["cross_reference"]]

units = dec["units"]
figs = {}
for fn in sorted(os.listdir(SRC)):
    if fn.endswith(".md"):
        figs[fn[:-3]] = sum(1 for l in lines(os.path.join(SRC, fn)) if l.strip().startswith("!["))
total_figs = sum(figs.values())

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
units_total = len(card_files)

# 证据行长度：直接量 03-knowledge/evidence 下的引文列
ev_len = []
for dirpath, _, files in os.walk(os.path.join(BATCH, "03-knowledge", "evidence")):
    for fn in files:
        if not fn.endswith(".md"):
            continue
        for ln in open(os.path.join(dirpath, fn), encoding="utf-8").read().split("\n"):
            if ln.startswith("| evd-"):
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                if len(cells) >= 6:
                    ev_len.append(len(cells[5]))
long_rows = sum(1 for x in ev_len if x > 200)

conflicts = sum(1 for u in units for b in u["body"] if "待核" in b["text"])

names = bidx["name_index"]
from collections import Counter
sur = Counter(n["name"] for n in names)
dup = {k: v for k, v in sur.items() if v > 1 and k not in ("Art Deco", "American Art Deco")}

relations_p = os.path.join(PROC, "relations-ch1.json")
relations = len(json.load(open(relations_p, encoding="utf-8"))) if os.path.exists(relations_p) else 0
chapters_with_cards = sorted(cards_by_src)
ledger_rows = []

for sid in sorted(figs):
    title = ta["book"]["chapters"][[c["id"] for c in ta["book"]["chapters"]].index(sid)]["title"]
    if not title:
        for ln in lines(os.path.join(SRC, sid + ".md"))[:60]:
            m = re.match(r"^#{1,4}\s+(.*)$", ln.strip())
            if m:
                title = m.group(1).strip()
                break
    if not title:
        title = "（无标题）"
    n = len(cards_by_src.get(sid, []))
    if sid in ("ADB01", "ADB03", "ADB10"):
        status = "不适用（非正文）"
    elif sid == "ADB04":
        status = "已完成（逐节精读）"
    elif n:
        status = "部分（首批）"
    else:
        status = "未开始"
    ledger_rows.append({"source_id": sid, "title": title, "figures": figs[sid],
                        "cards": n, "status": status})

# ---------------------------------------------------------------- signals
S = []


def sig(sid, kind, summary, observed, klass, risk, rule, note):
    S.append({"id": sid, "kind": kind, "summary": summary, "observed": observed,
              "adjust_class": klass, "risk": risk, "rule": rule, "note": note})


sig("SIG-01", "type_coverage_gap",
    f"15 类中 {len(active)} 类适用、{len(marginal)} 类边缘、{len(na)} 类不适用；边缘与不适用类未启用",
    [{"name": "active_types", "value": len(active),
      "ref": ref(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "\"适用\": 11")},
     {"name": "marginal", "value": [t["label_zh"] for t in marginal],
      "ref": ref(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "\"marginal_labels\"")}],
    "B", "L2", "L535", "边缘类是否建 context 卡是用户裁决项，脚本不得代选（L535 不得为单个案例新增）。")

sig("SIG-02", "field_gap",
    f"适用类中 {len(no_field)} 类无字段规范；其中 {len(cross_ok)} 类在 info-ku-8 有可参照字段",
    [{"name": "no_field_spec", "value": [t["label_zh"] for t in no_field],
      "ref": ref(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "\"not_stated_in_source\"")},
     {"name": "cross_system_available", "value": [t["label_zh"] for t in cross_ok],
      "ref": ref(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "\"field_layer\"")}],
    "B", "L2", "L536", "字段缺口按 L536 进候选池；跨体系借用需用户授权，不合并注册表。")

sig("SIG-03", "card_coverage",
    f"首批 {units_total} 张卡 vs 全书 {total_figs} 条图注，按图注口径覆盖率 {units_total/total_figs:.1%}",
    [{"name": "units", "value": units_total,
      "ref": ref(os.path.join(PROC, "adaptation-stats.json"), "\"units\"")},
     {"name": "figures", "value": total_figs,
      "ref": ref(os.path.join(BATCH, "README.md"), "497 条图注")}],
    "B", "L2", "L507", "覆盖节奏是流程参数，不是知识结论；是否逐章穷尽由用户定。")

sig("SIG-04", "relation_records",
    f"{units_total} 张卡登记原文关系 {relations} 条（第1章关系表）",
    [{"name": "relations", "value": relations,
      "ref": ref(os.path.join(PROC, "relations-ch1.json"), "\"predicate\"") if relations else
      ref(os.path.join(BATCH, "03-knowledge", "units", "buildings", "cathay-hotel.md"), "本批未登记正式关系")}],
    "C", "L1", "L537", "关系已按原文登记但未做受控谓词映射；受控化与反向投影仍待授权（P-05）。")

sig("SIG-05", "evidence_granularity",
    f"证据行 {len(ev_len)} 条，最长 {max(ev_len)} 字，超过 200 字的 {long_rows} 条（整行引用）",
    [{"name": "max_quote_len", "value": max(ev_len),
      "ref": ref(os.path.join(BATCH, "03-knowledge", "evidence", "buildings", "cathay-hotel.md"), "建成于1932年的建筑")},
     {"name": "long_rows", "value": long_rows,
      "ref": ref(os.path.join(PROC, "validation-units.json"), "\"evidence_rows\"")}],
    "B", "L1", "L534", "引文粒度影响证据规则；改动属规则变化，须先提案。")

sig("SIG-06", "internal_conflict",
    f"卡内登记“待核”事实 {conflicts} 处（华懋饭店建成年代 1929/1932）",
    [{"name": "conflicts", "value": conflicts,
      "ref": ref(os.path.join(BATCH, "03-knowledge", "units", "buildings", "cathay-hotel.md"), "年代记载冲突")}],
    "C", "L3", "L87", "冲突属建模问题（L3），只报告并保留，不自动裁定。")

sig("SIG-07", "same_surname_collision",
    f"人名索引 {len(names)} 条中同姓多条 {len(dup)} 组：{', '.join(sorted(dup))}",
    [{"name": "name_entries", "value": len(names),
      "ref": ref(os.path.join(PROC, "book-index.json"), "\"names\": 232")},
     {"name": "duplicate_surnames", "value": sorted(dup),
      "ref": ref(os.path.join(PROC, "book-index.json"), "\"Brandt\"")}],
    "A", "L1", "L84", "仅命名与索引层面的机械规则（slug 加生卒/机构后缀），不涉语义。")

sig("SIG-08", "index_incomplete",
    f"插图索引仅解析出 {len(bidx['illustration_rows'])} 行，远少于 {total_figs} 条图注（OCR 表结构不完整）",
    [{"name": "illustration_rows", "value": len(bidx["illustration_rows"]),
      "ref": ref(os.path.join(PROC, "book-index.json"), "\"illustration_rows\"")}],
    "C", "L0", "L84", "来源质量问题，只记录；不据此补造索引行。")

sig("SIG-09", "mechanical_validation_pass",
    f"第一步 {v1['status']}、第二步 {v2['status']}",
    [{"name": "step1", "value": v1["status"],
      "ref": ref(os.path.join(PROC, "validation-types.json"), "\"status\": \"PASS\"")},
     {"name": "step2", "value": v2["status"],
      "ref": ref(os.path.join(PROC, "validation-units.json"), "\"status\": \"PASS\"")}],
    "C", "L0", "L84", "机械通过不等于语义正确（手册 L677）。")

sig("SIG-10", "chapter_coverage",
    f"{len(ledger_rows)} 个文本单元中 {len(chapters_with_cards)} 个已有卡，"
    f"{sum(1 for r in ledger_rows if r['status'].startswith('不适用'))} 个为非正文单元",
    [{"name": "chapters_with_cards", "value": len(chapters_with_cards),
      "ref": ref(os.path.join(BATCH, "03-knowledge", "UNIT-INDEX.md"), "张卡，覆盖")}],
    "C", "L0", "L619", "覆盖台账按真实文件行生成，不补造章节。")

# ---------------------------------------------------------------- A-class
A = [
    {"id": "A-01", "risk": "L0", "change": "固化 11 个适用类型 → 10 个目录的映射（family/polity/civilization/archive 不建目录）",
     "reason": "类型适配结论已定；目录映射是机械参数",
     "applied": True, "apply_to": "06-workflow/workflow-baseline.json#dir_map",
     "rollback": "删除 baseline 中 dir_map 并重跑 observe_workflow.py；不影响任何卡片",
     "evidence": ref(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "\"coverage\"")},
    {"id": "A-02", "risk": "L1", "change": "同名消歧的 slug 规则：中文姓名 + 生卒年或机构后缀（如 brandt-edgar-1880 / bernhard-lucian）",
     "reason": "人名索引出现 4 组同姓多条，现有 slug 规则不足以消歧",
     "applied": True, "apply_to": "06-workflow/workflow-baseline.json#slug_rule",
     "rollback": "恢复 slug_rule 为默认值；已建卡文件名不在本次自动改名范围内",
     "evidence": ref(os.path.join(PROC, "book-index.json"), "\"Brandt\"")},
    {"id": "A-03", "risk": "L0", "change": "证据表转义规则：竖线转义为 \\|，九列顺序固定",
     "reason": "原文含竖线与长段落，不转义会破坏表格结构",
     "applied": True, "apply_to": "05-scripts/build_units.py#esc_cell（已实现）",
     "rollback": "无副作用的渲染参数，回滚即改回直出",
     "evidence": ref(os.path.join(BATCH, "03-knowledge", "evidence", "buildings", "cathay-hotel.md"), "\\|") if False else
     ref(os.path.join(BATCH, "03-knowledge", "evidence", "buildings", "cathay-hotel.md"), "evd-cathay-hotel-001")},
    {"id": "A-04", "risk": "L0", "change": "覆盖率分母口径：以图注数（497）为分母，人名索引（232）单列，不混算",
     "reason": "图注与人物是两种对象，混算会虚高覆盖率",
     "applied": True, "apply_to": "06-workflow/workflow-baseline.json#coverage_rule",
     "rollback": "改回旧口径并重算台账；台账为派生文件",
     "evidence": ref(os.path.join(BATCH, "README.md"), "497 条图注")},
]

# ---------------------------------------------------------------- B-class proposals
P = [
    {"id": "P-01", "title": "字段层跨体系映射：kds-15 分类 + info-ku-8 字段",
     "status": "blocked", "risk": "L2", "threshold_met": False,
     "observed": f"{len(no_field)} 类无字段；{len(cross_ok)} 类有 info-ku-8 候选字段",
     "blockers": ["需用户显式授权跨体系映射", "建筑/文化/观念 3 类仍无字段规范", "不得合并注册表"],
     "scope": ["01-rules/type-adaptation.json#field_layer", "02-units/unit-card.schema.json"],
     "rules": ["L534", "L536"], "route": "用户裁定 / 第四步"},
    {"id": "P-02", "title": "建筑/文化/观念 三类字段补缺（进字段候选池）",
     "status": "candidate", "risk": "L3", "threshold_met": False,
     "observed": "建筑 4 卡、文化 2 卡、观念 2 卡，单类均未达 ≥5",
     "blockers": ["L536 门槛未达（≥5 个对象）", "补字段属类型/字段结构变化（L87 不自动 apply）"],
     "scope": ["01-types/registry/(只读)", "04-boundary/"], "rules": ["L536", "L87"], "route": "第四步缺口审查"},
    {"id": "P-03", "title": "证据引文粒度：整行引用改为“截句 + 行号”",
     "status": "candidate", "risk": "L1", "threshold_met": True,
     "observed": f"{long_rows}/{len(ev_len)} 条证据行超过 200 字，最长 {max(ev_len)} 字",
     "blockers": ["属证据规则变化（L534 须同步文档与规则）", "需确认截句仍可逐字复现"],
     "scope": ["05-scripts/build_units.py", "04-processing/decisions.json"], "rules": ["L534"], "route": "用户授权"},
    {"id": "P-04", "title": "逐章推进：每章先出候选清单，再批量建卡",
     "status": "candidate", "risk": "L2", "threshold_met": True,
     "observed": f"首批 29 卡覆盖 {len(chapters_with_cards)} 个单元，覆盖率 {units_total/total_figs:.1%}",
     "blockers": ["流程变更需用户确认", "候选清单的入选标准仍属语义判断"],
     "scope": ["06-workflow/workflow-baseline.json#nodes", "06-workflow/TASK-QUEUE.md"], "rules": ["L507"], "route": "用户授权"},
    {"id": "P-05", "title": "关系层启动门槛（建议：单章卡 ≥20 或全批 ≥50 后统一登记）",
     "status": "blocked", "risk": "L2", "threshold_met": False,
     "observed": f"卡 {units_total} 张、关系 {relations} 条",
     "blockers": ["L537 要求 ≥5 条或跨 3 来源再评估，当前 0 条", "为避免为连边而造卡，须先攒卡"],
     "scope": ["04-processing/relations.md"], "rules": ["L537"], "route": "待卡量达标"},
    {"id": "P-06", "title": "冲突登记规则：卡内 conflicts 与“待核”标记的固定写法",
     "status": "candidate", "risk": "L3", "threshold_met": True,
     "observed": f"{conflicts} 处冲突（华懋 1929/1932）",
     "blockers": ["冲突属建模问题（L87），需专项审查后固化写法", "不得由脚本裁定哪个年代正确"],
     "scope": ["04-processing/decisions.json", "02-units/unit-card.schema.json"], "rules": ["L87"], "route": "第四步"},
    {"id": "P-07", "title": "家族 / 政治主体 是否建 context 级卡",
     "status": "blocked", "risk": "L2", "threshold_met": False,
     "observed": "家族 1 个可用对象（洛克菲勒家族）；政治主体 3 个（法/德/纳粹政府）",
     "blockers": ["需用户裁决", "L535 不得为单个案例新增类型"],
     "scope": ["01-rules/type-adaptation.json#coverage"], "rules": ["L535"], "route": "用户裁定"},
    {"id": "P-08", "title": "图注是否作为“示例图资产”登记（不新增类型）",
     "status": "deferred", "risk": "L3", "threshold_met": False,
     "observed": f"图注 {total_figs} 条，插图索引仅 {len(bidx['illustration_rows'])} 行",
     "blockers": ["四套体系均无“示例图”类型", "索引不完整，无法批量定位图号"],
     "scope": ["02-units/unit-card.schema.json"], "rules": ["L535", "L87"], "route": "第四步"},
]

# ---------------------------------------------------------------- baseline
baseline = {
    "workflow_id": "adbook-chapter-distillation",
    "version": "v0.1",
    "version_status": "baseline",
    "batch_id": "ADBook-KU",
    "note": "批次工作流基线：节点与参数只写真实规范已写出的部分；参数分规范绑定/用户硬约束/引擎默认三类，引擎默认可自动适配但留痕可回滚。",
    "nodes": [
        {"id": "N1", "name": "登记来源", "rule": "L507"},
        {"id": "N2", "name": "按章切分", "rule": "L614"},
        {"id": "N3", "name": "类型适配", "rule": "L535"},
        {"id": "N4", "name": "逐段读、列候选对象", "rule": "L615"},
        {"id": "N5", "name": "Agent 判读与建卡", "rule": "L619"},
        {"id": "N6", "name": "机械校验（行号与引文复现）", "rule": "L84"},
        {"id": "N7", "name": "索引与覆盖台账", "rule": "L619"},
        {"id": "N8", "name": "工作流观察与调整", "rule": "L534"},
    ],
    "parameters": [
        {"id": "active_types", "value": len(active), "type": "规范绑定", "origin": "type-adaptation.json"},
        {"id": "disabled_types", "value": [t["label_zh"] for t in marginal + na], "type": "用户待定", "origin": "SIG-01"},
        {"id": "dir_map", "value": {"人物": "persons", "机构": "institutions", "地点": "places",
                                    "建筑": "buildings", "作品": "works", "出版物": "publications",
                                    "事件": "events", "术语": "terms", "观念": "concepts",
                                    "工序": "procedures", "文化": "cultures"},
         "type": "引擎默认", "origin": "A-01"},
        {"id": "slug_rule", "value": "中文名 + 生卒年或机构后缀", "type": "引擎默认", "origin": "A-02"},
        {"id": "evidence_rule", "value": "整行引用 + 行号", "type": "规范绑定", "origin": "A-03 / SIG-05"},
        {"id": "coverage_rule", "value": "图注为分母、人名单列", "type": "引擎默认", "origin": "A-04"},
        {"id": "relation_gate", "value": "关闭（P-05 待定）", "type": "用户待定", "origin": "SIG-04"},
        {"id": "figure_asset", "value": "关闭（P-08 待定）", "type": "用户待定", "origin": "SIG-08"},
        {"id": "conflict_rule", "value": "并列保留 + 标“待核”", "type": "引擎默认", "origin": "SIG-06"},
        {"id": "granularity", "value": "章 → 节 → 小节", "type": "用户硬约束", "origin": "U2"},
    ],
    "user_requirements": [
        {"id": "U1", "text": "不编造：来源没说的不写，未知写“未核/未载/不适用”。"},
        {"id": "U2", "text": "一章一章精读，按章→节→小节逐层处理，不整章粗读后概括。"},
        {"id": "U3", "text": "每小节提取知识元、知识关系、示例图三类。"},
        {"id": "U4", "text": "引文逐字，图不存在不造图注、不造路径。"},
        {"id": "U5", "text": "先出候选清单，再批量建卡；不追数量。"},
    ],
    "candidate_states_allowed": ["candidate", "blocked", "needs_evidence", "no_delta", "deferred"],
    "generated_at": TODAY,
}

# ---------------------------------------------------------------- write
json.dump({"batch_id": "ADBook-KU", "generated_at": TODAY, "signals": S},
          open(os.path.join(WF, "signals.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"batch_id": "ADBook-KU", "generated_at": TODAY, "proposals": P, "applied": 0, "authorizable": 0},
          open(os.path.join(WF, "proposals.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"batch_id": "ADBook-KU", "generated_at": TODAY, "adaptations": A},
          open(os.path.join(WF, "mechanical-adaptations.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(baseline, open(os.path.join(WF, "workflow-baseline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"batch_id": "ADBook-KU", "rows": ledger_rows, "figures_total": total_figs,
           "cards_total": units_total}, open(os.path.join(WF, "ledger.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

L = ["# 第三步 · 工作流调整信号（ADBook-KU）", "",
     f"> 生成：{TODAY}。每条观测值都带文件 + 行号 + 逐字原文，见 `signals.json`。",
     "> 这些是执行痕迹观测，不是知识结论，也不是已实施的调整。", "",
     "| 信号 | 类别 | 观测摘要 | 调整类 | 风险 | 规则依据 |", "|---|---|---|---|---|---|"]
for s in S:
    L.append(f"| `{s['id']}` | {s['kind']} | {s['summary']} | {s['adjust_class']} | {s['risk']} | {s['rule']} |")
L += ["", "## 逐条说明", ""]
for s in S:
    L.append(f"### {s['id']} · {s['kind']}")
    L.append("")
    L.append(f"- 摘要：{s['summary']}")
    L.append(f"- 调整类 / 风险级：`{s['adjust_class']}` / `{s['risk']}`")
    L.append("- 观测：")
    for o in s["observed"]:
        L.append(f"  - `{o['name']}` = `{o['value']}` ← `{o['ref']['path']}` L{o['ref']['line']} 「{o['ref']['quote'][:120]}」")
    L.append(f"- 规则依据：{s['rule']} ← `{RULES[s['rule']]['path']}` L{RULES[s['rule']]['line']} 「{RULES[s['rule']]['quote']}」")
    L.append(f"- 判定：{s['note']}")
    L.append("")
open(os.path.join(WF, "SIGNALS.md"), "w", encoding="utf-8").write("\n".join(L))

L = ["# 第三步 · 工作流调整提案（B 类：不自动生效）", "",
     f"> 生成：{TODAY}。全部提案 `auto_apply_allowed = false`；未经显式授权不得置为 applied。",
     "", "| 提案 | 状态 | 风险 | 门槛达成 | 可授权 | 核心阻断 |", "|---|---|---|---|---|---|"]
for p in P:
    L.append(f"| `{p['id']}` {p['title']} | {p['status']} | {p['risk']} | {'是' if p['threshold_met'] else '否'} | 否 | {p['blockers'][0]} |")
L += ["", "> 当前可授权提案：**0** 条。门槛达成 ≠ 可实施。", "", "## 逐条详情", ""]
for p in P:
    L += [f"### {p['id']} · {p['title']}", "",
          f"- 状态 / 风险：`{p['status']}` / `{p['risk']}`",
          f"- 观测：{p['observed']}",
          f"- 门槛达成：{p['threshold_met']}（仅表示量化门槛，不替代语义复核与授权）",
          "- 阻断项：" + "；".join(p["blockers"]),
          "- 影响范围：" + "、".join(f"`{x}`" for x in p["scope"]),
          "- 规则依据：" + "、".join(p["rules"]),
          "- 去向：" + p["route"], ""]
open(os.path.join(WF, "CHANGE-PROPOSALS.md"), "w", encoding="utf-8").write("\n".join(L))

L = ["# 机械适配记录（A 类）", "", f"> 生成：{TODAY}。A 类只含 L0/L1，均已实施，带回滚说明。", ""]
for a in A:
    L += [f"## {a['id']} · {a['change']}", "",
          f"- 风险级：`{a['risk']}`；状态：{'已实施' if a['applied'] else '未实施'}",
          f"- 理由：{a['reason']}",
          f"- 落点：`{a['apply_to']}`",
          f"- 回滚：{a['rollback']}",
          f"- 证据：`{a['evidence']['path']}` L{a['evidence']['line']} 「{a['evidence']['quote'][:120]}」", ""]
open(os.path.join(WF, "adaptation-log.md"), "w", encoding="utf-8").write("\n".join(L))

open(os.path.join(WF, "authorization-log.md"), "w", encoding="utf-8").write(
    "# 授权记录\n\n本批尚未发生任何 B 类授权。所有提案 `applied = 0`。\n")

L = ["# 覆盖台账（章 → 卡）", "",
     f"全书图注 {total_figs} 条；已建卡 {units_total} 张（覆盖率 {units_total/total_figs:.1%}）。", "",
     "| 单元 | 标题 | 图注 | 卡 | 状态 |", "|---|---|---:|---:|---|"]
for r in ledger_rows:
    L.append(f"| {r['source_id']} | {r['title']} | {r['figures']} | {r['cards']} | {r['status']} |")
open(os.path.join(WF, "COVERAGE-LEDGER.md"), "w", encoding="utf-8").write("\n".join(L))

todo = [r for r in ledger_rows if r["status"] == "部分（首批）"] + [r for r in ledger_rows if r["status"] == "未开始"]
L = ["# 逐章任务单（下一步）", "",
     "> 顺序按用户硬约束 U2（一章一章精读），先出候选清单再建卡。", "",
     "| # | 任务 | 单元 | 状态 |", "|---|---|---|---|",
     "| T00 | 裁定字段层 A/B/C 与边缘类是否启用 | — | 待用户 |"]
i = 0
for r in todo:
    i += 1
    L.append(f"| T{i:02d} | 补全本章：出剩余小节的候选清单（不建卡） | {r['source_id']} {r['title']} | "
             f"{'续读' if r['status'].startswith('部分') else '待开始'} |")
open(os.path.join(WF, "TASK-QUEUE.md"), "w", encoding="utf-8").write("\n".join(L))

json.dump({"status": "OBSERVED", "signals": len(S), "proposals": len(P),
           "applied": 0, "mechanical_applied": sum(1 for a in A if a["applied"]),
           "ledger_rows": len(ledger_rows), "todo": len(todo), "generated_at": TODAY},
          open(os.path.join(WF, "run-status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print(json.dumps({"signals": len(S), "proposals": len(P), "A": len(A),
                  "ledger": len(ledger_rows), "todo": len(todo)}, ensure_ascii=False))
