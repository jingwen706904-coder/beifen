#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent 第四步机械校验：溯源复现 + 门槛重算 + 状态诚实 + 无占位符。

只校验「有出处、可复现、计数对得上、状态没撒谎」，不校验语义是否正确。
运行：python -X utf8 validate_boundary.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOUND = HERE.parent
AGENT = BOUND.parent
ROOT = AGENT.parent

BATCH = AGENT / "02-units" / "batches" / "ArtDeco-KU"
LIB = AGENT / "03-workflow" / "实源工作流"
RUN = LIB / "runs" / "879c2e152101d9a2"

OUT_FILES = [
    BOUND / "reviews" / "type-boundary-review.json",
    BOUND / "reviews" / "threshold-audit.json",
    BOUND / "pools" / "BOUNDARY-POOLS.json",
    BOUND / "discovery" / "DISCOVERY-STATE.json",
    BOUND / "chapters" / "CHAPTER-COVERAGE.json",
    BOUND / "reports" / "closure.json",
    BOUND / "reports" / "run-status.json",
]
# 校验器自己生成的报告不作为被校验产出，避免错误信息里的字样造成自指循环
MD_FILES = [p for p in (sorted(BOUND.glob("**/*.md")) + sorted(BOUND.glob("**/*.json")))
            if p.name not in ("validation.md", "validation.json")]
# 尖括号只用于抓『占位符』；真实精读稿里的 HTML 锚点 <a id="..."> / </a> 不是占位符，
# 先从待检文本里剔除成对 HTML 标签，再查剩余尖括号内容。
HTML_TAG = re.compile(r"</?[A-Za-z][^>\n]*>")
PLACEHOLDER = re.compile(r"<[^>\n]{1,80}>|\bTODO\b|\bFIXME\b|\bTBD\b|待补")
PY_LITERAL = re.compile(r"\bNone\b|\bTrue\b|\bFalse\b")
TOC_PATTERNS = [
    re.compile(r"^第\s*([0-9一二三四五六七八九十]+)\s*章\s*(.+)$"),
    re.compile(r"^序\s+(.+)$"),
    re.compile(r"^(结语|后记|参考文献|人名索引|插图索引)\s*(.*)$"),
    re.compile(r"^([一二三四五六七八九十]+)、\s*(.+)$"),
    re.compile(r"^（([一二三四五六七八九十]+)）\s*(.+)$"),
    re.compile(r"^(\d+)\.\s*(.+)$"),
    re.compile(r"^\((\d+)\)\s*(.+)$"),
]

errors: list[str] = []
warns: list[str] = []
stats: Counter = Counter()
refs_per_file: dict[str, int] = {}


def check(cond: bool, msg: str) -> bool:
    if not cond:
        errors.append(msg)
    return cond


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def jlines(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8-sig").splitlines() if l.strip()]


def collect_refs(node, sink: list):
    if isinstance(node, dict):
        if {"path", "sha256", "line", "quote"} <= set(node):
            sink.append(node)
        else:
            for v in node.values():
                collect_refs(v, sink)
    elif isinstance(node, list):
        for v in node:
            collect_refs(v, sink)


def verify_ref(ref: dict) -> None:
    rel = ref.get("path", "")
    p = ROOT / rel
    stats["refs_checked"] += 1
    if not check(p.is_file(), f"SourceRef 文件不存在：{rel}"):
        return
    raw = p.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not check(digest == ref.get("sha256"), f"sha256 不符：{rel}"):
        return
    lines = raw.decode("utf-8-sig").splitlines()
    ln = ref.get("line")
    if not check(isinstance(ln, int) and 1 <= ln <= len(lines), f"行号越界：{rel}:{ln}"):
        return
    line = lines[ln - 1]
    quote = ref.get("quote", "")
    if not check(quote in line, f"引文无法在该行复现：{rel}:{ln} :: {quote[:60]!r}"):
        return
    stats["refs_reproduced"] += 1

    key, value = ref.get("key"), ref.get("value")
    if key is None:
        return
    stats["refs_with_key"] += 1
    ok = False
    try:
        obj = json.loads(line.strip().rstrip(","))
        if isinstance(obj, dict):
            ok = obj.get(key) == value
    except (json.JSONDecodeError, ValueError):
        pass
    if not ok:
        m = re.search(r'"' + re.escape(str(key)) + r'"\s*:\s*("([^"]*)"|null|true|false|-?\d+)', line)
        if m:
            raw_v = m.group(1)
            ok = (raw_v == "null" and value is None) or (m.group(2) == str(value))
    if not ok:
        j = json.dumps(value, ensure_ascii=False)
        ok = ((value is None and "null" in line) or j in line or str(value) in line)
    check(ok, f"SourceRef 的 key/value 与磁盘不符：{rel}:{ln} key={key} value={value!r}")


def main() -> int:
    # ---------- 0. 产出完整性
    docs = {}
    for p in OUT_FILES:
        if not check(p.is_file(), f"缺少第四步产出：{p.name}"):
            continue
        docs[p.name] = jload(p)

    # ---------- 1. 逐条 SourceRef 复现
    refs: list[dict] = []
    for name, d in docs.items():
        before = len(refs)
        collect_refs(d, refs)
        refs_per_file[name] = len(refs) - before
    for r in refs:
        verify_ref(r)
    stats["refs_total"] = len(refs)

    # ---------- 2. 规则锚定重新解析（36 条）
    cfg = jload(BOUND / "config" / "boundary-rules.json")
    for a in cfg["anchors"]:
        rel = cfg["sources"][a["source_id"]]
        p = ROOT / rel
        if not check(p.is_file(), f"锚定来源缺失：{rel}"):
            continue
        lines = p.read_text(encoding="utf-8-sig").splitlines()
        hits = [i + 1 for i, l in enumerate(lines) if a["needle"] in l]
        check(len(hits) == 1, f"锚定 {a['id']} 命中 {len(hits)} 处（应为 1）")
        stats["anchors_checked"] += 1
    stats["anchors_expected"] = len(cfg["anchors"])

    # ---------- 3. 从磁盘重算真实计数
    cat = jlines(BATCH / "04-processing" / "catalog.jsonl")
    relc = jlines(BATCH / "04-processing" / "relation-candidates.jsonl")
    fig = jlines(RUN / "figures.jsonl")
    sec = jlines(RUN / "sections.jsonl")
    man = jload(RUN / "manifest.json")
    st = jload(RUN / "status.json")
    idx = jload(BATCH / "03-knowledge" / "units" / "_index.json")
    sreg = jload(BATCH / "02-sources" / "registry.yml")["sources"]
    kds = jload(AGENT / "01-types" / "registry" / "kds-15.json")
    bcfg = jload(BATCH / "01-rules" / "batch.json")
    step3 = jload(AGENT / "03-workflow" / "proposals" / "CHANGE-PROPOSALS.json")
    inv = jload(AGENT / "sources" / "chapter-inventory.json")
    lcfg = jload(LIB / "配置.json")
    adbook_cfg = jload(BATCH.parent / "ADBook-KU" / "01-rules" / "batch.json")
    toc_lines = (BATCH.parent / "ADBook-KU" / "02-sources" / "ADB03.md").read_text(
        encoding="utf-8").splitlines()
    adbook_counts = {
        "adbook_toc_lines": len(toc_lines),
        "adbook_toc_entries": sum(
            1 for l in toc_lines
            if l.strip() and not l.strip().startswith("#")
            and any(p.match(l.strip()) for p in TOC_PATTERNS)),
        "adbook_stage": adbook_cfg["stage"],
        "adbook_no_units": adbook_cfg["no_units"],
    }

    real = {
        "catalog_rows": len(cat),
        "catalog_admit": sum(1 for x in cat if x.get("decision") == "admit"),
        "catalog_pending": sum(1 for x in cat if x.get("decision") == "pending"),
        "catalog_reject": sum(1 for x in cat if x.get("decision") == "reject"),
        "relation_candidates": len(relc),
        "figure_rows": len(fig),
        "figure_kinds": dict(Counter(x.get("kind") for x in fig)),
        "segments": len(sec), "documents": len(man), "units": len(idx),
        "registered_types": len(kds["types"]), "used_types": len(bcfg["directories"]),
        "step3_proposals": len(step3["proposals"]),
        "step3_applied": step3.get("applied_count", 0),
        "step3_apply_allowed": step3.get("apply_allowed_count", 0),
        "chapter_pdf_count": inv.get("file_count", 0),
        "book_root": lcfg.get("book_root"),
    }
    real.update(adbook_counts)
    used_set = set(bcfg["directories"])
    real["unused_types"] = sorted(x["label_zh"] for x in kds["types"] if x["label_zh"] not in used_set)
    real["null_id_used"] = sorted(x["label_zh"] for x in kds["types"]
                                  if x.get("id") is None and x["label_zh"] in used_set)
    real["p4_questions"] = sorted({x["type_test"] for x in cat
                                   if x.get("decision") == "admit" and x.get("type_test")})
    reg_tests = {x["label_zh"]: x.get("admission_test") for x in kds["types"]}
    real["p4_match"] = sum(1 for x in cat if x.get("decision") == "admit"
                           and reg_tests.get(x.get("type")) == x.get("type_test"))
    real["p4_admit"] = sum(1 for x in cat if x.get("decision") == "admit" and x.get("type_test"))
    by_type_q: dict[str, set] = {}
    for x in cat:
        if x.get("decision") == "admit" and x.get("type_test"):
            by_type_q.setdefault(x["type"], set()).add(x["type_test"])
    real["p4_type_match"] = sum(1 for zh, qs in by_type_q.items()
                                if len(qs) == 1 and reg_tests.get(zh) == next(iter(qs)))

    groups: dict[str, list] = {}
    for x in relc:
        groups.setdefault(x.get("source_reading"), []).append(x.get("source_id"))
    ig = {k: v.get("independence_group") for k, v in sreg.items()}
    real["predicate_groups"] = len(groups)
    real["predicate_rows"] = {
        k: {"count": len(v), "distinct_source_groups": len({ig[s] for s in v if ig.get(s)})}
        for k, v in groups.items()
    }
    real["reassessment"] = sorted(k for k, v in real["predicate_rows"].items()
                                  if v["count"] >= 5 or v["distinct_source_groups"] >= 3)

    # ---------- 4. 与产出比对
    if "type-boundary-review.json" in docs:
        R = docs["type-boundary-review.json"]
        check(R["registered_type_count"] == real["registered_types"], "注册类型数不符")
        check(R["used_type_count"] == real["used_types"], "使用类型数不符")
        check(sorted(R["unused_types"]) == real["unused_types"], "未使用类型不符")
        check(sorted(R["null_id_types_used_in_batch"]) == real["null_id_used"], "null id 类型不符")
        check(len(R["p4_decision_questions_observed"]) == len(real["p4_questions"]), "P4 判定问数量不符")
        check(sum(1 for q in R["p4_decision_questions_observed"]
                  if q["matches_registry_admission_test"]) == real["p4_type_match"],
              "P4 逐字一致数（按类型）不符")
        check(real["p4_match"] == real["p4_admit"], "存在与注册表不一致的 type_test（按记录）")
        check(R["promoted_count"] == 0, "类型审查出现晋升")
        check(not R["new_types_created"], "类型审查创建了新类型")
        for p in R["adjacent_type_pairs"]:
            check(p["single_discriminating_question"] is None, f"{p['pair']} 擅自写了 P4 判定问")
            check(p["decision"] == "pending_agent_review", f"{p['pair']} 相邻类型被擅自裁决")
            check(p["needs_agent_decision"] is True, f"{p['pair']} 缺少待裁决标记")
        stats["adjacent_pairs_checked"] = len(R["adjacent_type_pairs"])

    if "threshold-audit.json" in docs:
        T = docs["threshold-audit.json"]
        check(T["total_promoted"] == 0 and T["total_new_types"] == 0
              and T["total_new_fields"] == 0 and T["total_new_predicates"] == 0, "门槛核算出现晋升")
        nt = T["new_type"]
        check(nt["observed_pending"] == real["catalog_pending"], "pending 计数不符")
        check(nt["observed_reject_mention"] == real["catalog_reject"], "reject 计数不符")
        check(nt["candidate_count"] == 0 and nt["promoted_count"] == 0, "新类型候选/晋升非零")
        pr = T["predicate"]
        check(pr["observed_relation_candidates"] == real["relation_candidates"], "关系候选数不符")
        check(pr["distinct_source_readings"] == real["predicate_groups"], "关系表述分组数不符")
        check(pr["promoted_count"] == 0, "谓词出现晋升")
        for row in pr["rows"]:
            exp = real["predicate_rows"].get(row["source_reading"])
            if not check(exp is not None, f"未知关系表述：{row['source_reading']}"):
                continue
            check(row["record_count"] == exp["count"], f"{row['source_reading']} 条数不符")
            check(row["distinct_source_groups"] == exp["distinct_source_groups"],
                  f"{row['source_reading']} 独立来源组数不符")
            check(row["promoted"] is False, f"{row['source_reading']} 被晋升")
            check(row["status"] == "reassessment_only"
                  if row["threshold_met_for_reassessment"] else row["status"] == "accumulating",
                  f"{row['source_reading']} 状态与门槛不符")
        check(sorted(pr["reassessment_rows"]) == real["reassessment"], "再评估行不符")
        check(pr["verdict"] == "reassessment_only_no_promotion", "谓词结论不是「仅再评估」")
        dg = T["discovery_gate"]
        check(dg["admitted_units_in_batch"] == real["catalog_admit"], "过准入 KU 数不符")
        check(dg["count_ge_20"] == (real["catalog_admit"] >= 20), "20 KU 计数判断不符")
        check(dg["triggered"] is False, "脚本擅自触发了增量发现")
        fa = T["figure_asset"]
        check(fa["figure_rows"] == real["figure_rows"], "图示行数不符")
        check(fa["figure_kinds"] == real["figure_kinds"], "图示种类统计不符")
        check(fa["unresolved_image_references"] == st.get("unresolved_image_references"), "未定位引用数不符")
        check(fa["located_image_references"] == st.get("located_image_references"), "已定位引用数不符")
        check(fa["new_type_candidates"] == 0 and fa["promoted_count"] == 0, "图示侧出现新类型或晋升")
        sp = T["step3_proposals"]
        check(sp["total"] == real["step3_proposals"], "第三步提案数不符")
        check(sp["applied"] == real["step3_applied"], "第三步已实施数不符")
        check(sp["apply_allowed"] == real["step3_apply_allowed"], "第三步可授权数不符")
        check(sp["admitted_to_step4_review"] == 0, "未授权提案进入了第四步裁决")
        stats["threshold_rows_checked"] = len(pr["rows"])

    if "BOUNDARY-POOLS.json" in docs:
        P = docs["BOUNDARY-POOLS.json"]
        check(P["entry_count"] == len(P["entries"]), "缺口池条数不符")
        check(P["promoted_count"] == 0, "缺口池出现晋升")
        check(P["deleted_count"] == 0, "缺口池出现删除")
        for e in P["entries"]:
            check(e["status"] == "in_pool", f"{e['pool_id']} 不在池中")
            check(e["promoted"] is False, f"{e['pool_id']} 被晋升")
            check(e["decision"] == "pending_agent_review", f"{e['pool_id']} 被擅自裁决")
            check(e["lifecycle"]["deletable"] is False, f"{e['pool_id']} 生命周期允许删除")
            check(e["lifecycle"]["state"] == "active", f"{e['pool_id']} 生命周期状态异常")
        stats["pool_entries_checked"] = len(P["entries"])

    if "DISCOVERY-STATE.json" in docs:
        S = docs["DISCOVERY-STATE.json"]
        check(S["triggered"] is False, "发现状态被触发")
        check(all(v == 0 for v in S["nodes_created"].values()), "脚本创建了结构节点")
        check(S["ku_count_observed"] == real["units"], "KU 索引数不符")
        check(len(S["layers"]) == 5, "五层门槛表不完整")
        G = S["graph_readiness"]
        check(G["status"] == "NOT_READY", "图谱被标为就绪")
        check(G["observed"]["formal_relations"] == 0
              and G["observed"]["structure_nodes"] == 0
              and G["observed"]["ku_with_topic_membership"] == 0,
              "图谱观测里凭空出现正式关系/结构节点/membership")
        check(G["observed"]["relation_candidates_pending"] == real["relation_candidates"],
              "图谱 pending 关系数不符")
        check(G["observed"]["ku_cards"] == real["units"], "图谱 KU 数不符")
        check(len(G["anchors"]) == 6, "图谱规则锚定不全")
        stats["discovery_layers_checked"] = len(S["layers"])

    if "CHAPTER-COVERAGE.json" in docs:
        C = docs["CHAPTER-COVERAGE.json"]
        check(C["chapter_pdf_count"] == real["chapter_pdf_count"], "章节 PDF 登记数不符")
        check(C["book_root"] == real["book_root"], "book_root 不符")
        check(C["row_count"] == len(C["rows"]), "章节台账行数与 rows 长度不符")
        check(C["world_design_history_status"] == "NO_INPUT", "《世界设计史》章节状态不符")
        check(C["world_design_history_rows"] == 0, "《世界设计史》章节未交付却生成了行")
        check(C["book_root"] in (None, ""), "NO_INPUT 但 book_root 非空")
        t = C["adbook_toc"]
        check(C["status"] == "STRUCTURE_ONLY_ADBOOK", "ADBook 结构台账状态不符")
        check(t["row_count"] == C["row_count"], "ADBook 目录条数与台账行数不符")
        check(t["row_count"] == real["adbook_toc_entries"],
              f"ADBook 目录条数与磁盘重算不符（{t['row_count']} vs {real['adbook_toc_entries']}）")
        check(t["leaf_count"] == sum(1 for x in C["rows"] if x["is_leaf"]), "最细小节数不符")
        check(t["batch_stage"] == real["adbook_stage"], "ADBook 批次阶段不符")
        check(t["no_units"] == real["adbook_no_units"], "ADBook no_units 状态不符")
        for x in C["rows"]:
            check(x["knowledge_units"] == "未提取" and x["knowledge_relations"] == "未提取"
                  and x["figure_evidence"] == "未提取", f"{x['subsection']} 预填了提取结果")
            check(x["is_world_design_history"] is False, f"{x['subsection']} 被误标为设计史章节")
            check(x["toc_quote"] == x["source_ref"]["quote"], f"{x['subsection']} 目录原文与 SourceRef 不一致")
        check(C["existing_real_sample"]["is_chapter_coverage"] is False, "论文台账被当成章节覆盖")
        check(C["existing_real_sample"]["segments"] == real["segments"], "逐段样例段数不符")
        check(len(C["reading_standard"]["user_hard_constraints"]) == 5, "用户硬约束 U1–U5 缺失")
        stats["chapter_rows_checked"] = C["row_count"]

    if "closure.json" in docs:
        K = docs["closure.json"]
        check(K["closure_required"] is False, "无裁决却要求闭环")
        check(K["decisions_made_by_user"] == 0, "凭空出现用户裁决")
        check(not K["registry_changes"], "凭空出现注册表改动")
        check(K["total_promoted"] == 0, "闭环报告晋升数非零")

    if "run-status.json" in docs:
        U = docs["run-status.json"]
        check(U["promoted_count"] == 0 and U["structure_nodes_created"] == 0, "run-status 出现晋升")
        check(U["discovery_triggered"] is False, "run-status 声称发现已触发")
        check(U["anchors_resolved"] == stats["anchors_expected"], "run-status 锚定数不符")
        check(U["real_batch"]["documents"] == real["documents"], "run-status 文献数不符")
        check(U["real_batch"]["segments"] == real["segments"], "run-status 段数不符")
        check(U["real_batch"]["units"] == real["units"], "run-status 卡数不符")
        check(U["chapter_rows"] == docs["CHAPTER-COVERAGE.json"]["row_count"],
              "run-status 章节行数与台账不符")

    # ---------- 5. 占位符 / Python 值直出
    for p in MD_FILES:
        text = p.read_text(encoding="utf-8-sig")
        if p.name == "boundary.schema.json":
            continue  # schema 描述允许尖括号作为说明文字
        # 真实精读稿含 HTML 锚点 <a id="sec-N">：先剔除合法 HTML 标签再查占位符。
        # 用等长空格替换以保持行号不变。
        scrubbed = HTML_TAG.sub(lambda m: " " * len(m.group()), text)
        for m in PLACEHOLDER.finditer(scrubbed):
            line = scrubbed[:m.start()].count("\n") + 1
            check(False, f"占位符/伪状态：{p.relative_to(BOUND).as_posix()}:{line} :: {m.group()[:50]}")
        for m in PY_LITERAL.finditer(text):
            line = text[:m.start()].count("\n") + 1
            check(False, f"Python 值直出：{p.relative_to(BOUND).as_posix()}:{line} :: {m.group()}")
        stats["files_scanned"] += 1

    # ---------- 6. 报告
    status = "PASS" if not errors else "FAIL"
    result = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "source_refs": {"total": stats["refs_total"],
                        "reproduced": stats["refs_reproduced"],
                        "with_key_value": stats["refs_with_key"],
                        "per_file": refs_per_file},
        "anchors_checked": stats["anchors_checked"],
        "threshold_rows_checked": stats["threshold_rows_checked"],
        "pool_entries_checked": stats["pool_entries_checked"],
        "adjacent_pairs_checked": stats["adjacent_pairs_checked"],
        "chapter_rows_checked": stats["chapter_rows_checked"],
        "files_scanned": stats["files_scanned"],
        "recomputed_real_counts": real,
        "errors": errors, "warnings": warns,
        "not_checked": [
            "类型边界的语义判定（P4 单一区分问题由 Agent 裁决）",
            "11 条候选关系的端点、方向与是否成立",
            "161 条图像引用是否真能对应到原 PDF 的图版",
            "56 张卡的类型归属与准入是否正确",
            "Topic/Theme/Dimension/Domain 的研究问题与共现稳定性",
            "用户身份与授权真实性",
        ],
        "note": "机械 PASS 只说明产出可溯源、计数可重算、状态诚实；不等于语义正确或知识成立。",
    }
    (BOUND / "reports").mkdir(parents=True, exist_ok=True)
    (BOUND / "reports" / "validation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    o = ["# 第四步 · 机械校验报告", "",
         f"> 生成：{result['generated_at']}　·　状态 **{status}**", "",
         "## 复现与重算", "",
         f"- SourceRef：{stats['refs_total']} 条，逐条回磁盘复现 {stats['refs_reproduced']} 条；"
         f"带 key/value 复核 {stats['refs_with_key']} 条。",
         f"- 规则锚定：{stats['anchors_checked']} / {stats['anchors_expected']} 条唯一命中。",
         f"- 门槛行重算 {stats['threshold_rows_checked']} 行；缺口池 {stats['pool_entries_checked']} 条；"
         f"相邻类型对 {stats['adjacent_pairs_checked']} 组；章节台账 {stats['chapter_rows_checked']} 行。",
         f"- 占位符 / 伪状态扫描：{stats['files_scanned']} 个文件。", "",
         "## 真实计数（从磁盘重算，非产出自述）", "",
         "| 项 | 值 |", "|---|---|"]
    for k in ["catalog_rows", "catalog_admit", "catalog_pending", "catalog_reject",
              "relation_candidates", "figure_rows", "segments", "documents", "units",
              "registered_types", "used_types",               "p4_questions", "p4_match", "p4_admit", "p4_type_match",
              "predicate_groups", "reassessment", "step3_proposals", "step3_applied",
              "step3_apply_allowed", "chapter_pdf_count",
              "adbook_toc_lines", "adbook_toc_entries", "adbook_stage", "adbook_no_units"]:
        v = real[k]
        o.append(f"| `{k}` | {json.dumps(v, ensure_ascii=False)} |")
    o += ["", "## 错误", ""]
    o += [f"- {e}" for e in errors] if errors else ["- 无。"]
    o += ["", "## 未校验（留给 Agent 与用户）", ""]
    o += [f"- {x}" for x in result["not_checked"]]
    o += ["", "---", "", result["note"]]
    (BOUND / "reports" / "validation.md").write_text("\n".join(o).rstrip() + "\n", encoding="utf-8")

    print(f"{status}: refs={stats['refs_total']} reproduced={stats['refs_reproduced']} "
          f"anchors={stats['anchors_checked']} errors={len(errors)}")
    for e in errors[:30]:
        print("  ERROR", e)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
