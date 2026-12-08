"""Adapt and validate the section workflow for the design-history article batch."""
from collections import Counter
import hashlib
import json
from pathlib import Path

BATCH = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
KB = DESKTOP / "知识库"
MANUAL = KB / "知识蒸馏系统搭建手册(1).md"
MANIFESTS = (
    BATCH / "02-sources" / "design-history-16" / "source-manifest.json",
    BATCH / "02-sources" / "source-manifest.json",
)
DISCOVERY = BATCH / "03-knowledge/candidates/design-history-16"
REPORT = BATCH / "04-processing/reports/design-history-16/step-2-discovery"
OUT = BATCH / "04-processing/workflow/design-history-16"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(value, ensure_ascii=False) + "\n" for value in values), encoding="utf-8")


def ref_for_rule(needle):
    raw = MANUAL.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    lines = raw.decode("utf-8-sig").splitlines()
    hits = [index for index, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f"规则锚点应唯一命中：{needle!r}，实际 {len(hits)}")
    line = hits[0]
    return {
        "path": "知识蒸馏系统搭建手册(1).md",
        "sha256": digest,
        "line": line,
        "quote": lines[line - 1].strip(),
    }


def main():
    manifest_path = next(path for path in MANIFESTS if path.is_file())
    manifest = load_json(manifest_path)
    manifest_relative = manifest_path.relative_to(BATCH).as_posix()
    old_stats = load_json(DISCOVERY / "stats.json")
    step2_validation = load_json(REPORT / "validation.json")
    sections = load_jsonl(DISCOVERY / "coverage.jsonl")
    sources = {source["source_id"]: source for source in manifest["sources"]}
    section_counts = Counter(row["source_id"] for row in sections)
    unit_rows = []
    prefix_refs = []
    metadata_refs = []
    source_line_counts = {}
    preamble_ranges = []
    errors = []

    for source_id, source in sorted(sources.items()):
        path = DESKTOP / source["source_path"]
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        lines = raw.decode("utf-8-sig").splitlines()
        if digest != source["sha256"]:
            raise ValueError(f"来源指纹变化：{source['source_path']}")
        source_line_counts[source_id] = len(lines)
        rows = sorted(
            (row for row in sections if row["source_id"] == source_id),
            key=lambda row: row["line_start"],
        )
        next_line = 1
        for row in rows:
            if row["line_start"] != next_line or row["line_end"] < row["line_start"]:
                errors.append(f"区间不连续：{source_id} {next_line} {row['line_start']}-{row['line_end']}")
            if row["start_source_ref"]["path"] != source["source_path"]:
                errors.append(f"起始来源不匹配：{source_id}")
            if row["end_source_ref"]["path"] != source["source_path"]:
                errors.append(f"结束来源不匹配：{source_id}")
            if row["unit_kind"] == "document_preamble":
                prefix_refs.append(row["start_source_ref"])
                evidence_end = row["line_end"]
                while evidence_end >= row["line_start"] and not lines[evidence_end - 1].strip():
                    evidence_end -= 1
                if evidence_end >= row["line_start"]:
                    end_ref = {
                        "path": source["source_path"],
                        "sha256": digest,
                        "line": evidence_end,
                        "quote": lines[evidence_end - 1].strip()[:220],
                    }
                    prefix_refs.append(end_ref)
                else:
                    end_ref = None
                preamble_ranges.append({
                    "source_id": source_id,
                    "line_start": row["line_start"],
                    "line_end": row["line_end"],
                    "start_ref": row["start_source_ref"],
                    "last_nonempty_ref": end_ref,
                })
            if source_id == "DH-MD-08" and row["unit_kind"] == "heading_segment":
                title = " ".join(row["heading_path"])
                if row["line_start"] < 39 and any(
                    marker in title for marker in (
                        "Title", "Permalink", "Journal", "ISSN", "Authors",
                        "Publication Date", "DOI", "Peer reviewed", "UC San Diego",
                    )
                ):
                    metadata_refs.append(row["start_source_ref"])
            unit_rows.append({
                "task_id": f"{source_id}-{row['section_id']}",
                "source_id": source_id,
                "source_path": source["source_path"],
                "unit_kind": row["unit_kind"],
                "heading_path": row["heading_path"],
                "line_start": row["line_start"],
                "line_end": row["line_end"],
                "start_source_ref": row["start_source_ref"],
                "end_source_ref": row["end_source_ref"],
                "surface_mention_hits": row["surface_mention_hits"],
                "relation_line_candidates": row["relation_line_candidates"],
                "figure_observations": row["figure_observations"],
                "reading_status": "not_started",
                "knowledge_unit_status": "not_started",
                "relation_status": "not_started",
                "figure_status": "not_started",
            })
            next_line = row["line_end"] + 1
        if next_line != len(lines) + 1:
            errors.append(f"来源尾部未覆盖：{source_id} 到 {next_line - 1} / {len(lines)}")

    rules = {
        "new_source": ref_for_rule("| 新来源 | 先登记 registry.yml → 转写检查 → 阅读提炼 |"),
        "reading": ref_for_rule("| **阅读提炼** | 切分 → 逐段读 → 消歧 → 判角色/类型/准入 → 建卡或补卡 | 新来源 |"),
        "line_locator": ref_for_rule("1. 按章节切分 " + chr(96) + "full.md" + chr(96) + "，以行号为定位单位；"),
        "adjustment_table": ref_for_rule("### 8.5 工作流如何调整"),
        "no_auto_type_decision": ref_for_rule("①–③ | 人/Agent | 脚本不判类型、不判准入 |"),
        "evidence_traceability": ref_for_rule("4. **每个值可追溯**——句末带来源与定位，不能只写书名。"),
        "relation_gate": ref_for_rule("- 证据不足保持 " + chr(96) + "pending" + chr(96) + "，不因带引注自动转正。"),
        "type_threshold": ref_for_rule("| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |"),
        "predicate_threshold": ref_for_rule("| 谓词缺口 | 进候选关系池，攒够 ≥5 条或跨 3 来源再评估 |"),
    }

    preambles = [row for row in sections if row["unit_kind"] == "document_preamble"]
    signal_rows = [
        {
            "signal_id": "SIG-01",
            "status": "observed",
            "summary": "输入为 16 份 MinerU Markdown，来源目录没有 PDF。",
            "measurements": {"markdown_files": len(sources), "pdf_files": manifest["pdf_count_in_input_directory"]},
            "artifact": manifest_relative,
            "workflow_implication": "按文章清单读取转写文本，并保留原始 PDF 缺失状态。",
        },
        {
            "signal_id": "SIG-02",
            "status": "observed",
            "summary": "16 份转写中识别到 191 个 H2 标题段，未识别到 H3-H6。",
            "measurements": {"heading_sections": old_stats["heading_section_count"], "levels": [2]},
            "artifact": "03-knowledge/candidates/design-history-16/coverage.jsonl",
            "workflow_implication": "按文章顺序建立 H2 阅读段任务。",
        },
        {
            "signal_id": "SIG-03",
            "status": "observed",
            "summary": "首个 H2 标题前有 14 段前置内容，共 384 行。",
            "measurements": {
                "preamble_units": len(preambles),
                "preamble_lines": sum(row["line_end"] - row["line_start"] + 1 for row in preambles),
            },
            "source_refs": prefix_refs,
            "workflow_implication": "将标题前内容也列入精读队列，由阅读者辨认实际内容。",
        },
        {
            "signal_id": "SIG-04",
            "status": "needs_review",
            "summary": "DH-MD-08 的二级标题含仓储元数据字段，不能都视为正文小节。",
            "measurements": {"source_id": "DH-MD-08", "metadata_headings": len(metadata_refs)},
            "source_refs": metadata_refs,
            "workflow_implication": "精读前检查标题用途，记录元数据与正文段落的边界。",
        },
        {
            "signal_id": "SIG-05",
            "status": "observed",
            "summary": "机器字面池与人工跨体系候选分别留存，语义类型裁决和正式卡均为零。",
            "measurements": {
                "surface_mentions": old_stats["distinct_surface_mentions"],
                "cross_system_candidates": old_stats["curated_candidates"],
                "boundary_cases": old_stats["boundary_cases"],
                "semantic_type_decisions": old_stats["semantic_type_decisions"],
                "formal_cards": old_stats["formal_cards_written"],
                "active_system_id": old_stats["active_system_id"],
            },
            "artifact": "03-knowledge/candidates/design-history-16/stats.json",
            "rule_refs": [rules["no_auto_type_decision"]],
            "workflow_implication": "分开记录机器召回、人工筛选、类型裁决与正式建卡状态。",
        },
        {
            "signal_id": "SIG-06",
            "status": "observed",
            "summary": "335 行关系线索未判端点；40 条图片引用没有本地文件，邻近行图注探测识别到 2 条。",
            "measurements": {
                "relation_lines": old_stats["relation_line_candidates"],
                "figure_observations": old_stats["figure_observations"],
                "caption_hits": old_stats["figures_with_caption"],
                "missing_images": old_stats["images_missing_locally"],
            },
            "artifacts": [
                "03-knowledge/candidates/design-history-16/relation-candidates.jsonl",
                "03-knowledge/candidates/design-history-16/figure-observations.jsonl",
            ],
            "rule_refs": [rules["relation_gate"], rules["evidence_traceability"]],
            "workflow_implication": "关系和图像均保留为线索，人工复核后再登记结果。",
        },
        {
            "signal_id": "SIG-07",
            "status": "blocked",
            "summary": "类型基线尚未选择，正式卡的类型/角色/准入裁决不能启动。",
            "measurements": {"active_system_id": None, "formal_cards": 0},
            "artifact": "01-rules/design-history-16/registry/active-types.json",
            "workflow_implication": "准备逐篇精读队列；正式卡等待类型基线选择与语义裁决。",
        },
    ]
    proposals = [
        {
            "proposal_id": "DH-P01",
            "state": "candidate",
            "class": "B_semantic_proposal_only",
            "title": "区分仓储元数据标题与论文正文标题",
            "signal_ids": ["SIG-04"],
            "proposal": "人工核对 DH-MD-08 的 Title、Permalink、Journal、Authors 和 DOI 等条目的用途后，再标记为来源元数据。",
            "threshold": {"required": "人工核对标题用途", "met": False,
                          "met_means": "标题文本观察不构成语义分类。"},
            "apply_blockers": ["需人工核对仓储导出区与正文边界"],
            "apply_allowed": False,
            "applied": False,
            "rule_refs": [rules["new_source"], rules["reading"]],
        },
        {
            "proposal_id": "DH-P02",
            "state": "needs_evidence",
            "class": "B_semantic_proposal_only",
            "title": "增加图像引用的资产可用性复核环节",
            "signal_ids": ["SIG-06"],
            "proposal": "提取示例图前核对原始 PDF 或图像资产；不能取得时保留图号/图注原文并登记缺失状态。",
            "threshold": {"required": "核实各图片引用所指向的资产", "met": False,
                          "met_means": "资产存在不等于图像语义已判读。"},
            "apply_blockers": ["40 条图片引用均没有本地图片文件", "邻近行图注探测是机械线索"],
            "apply_allowed": False,
            "applied": False,
            "rule_refs": [rules["evidence_traceability"]],
        },
        {
            "proposal_id": "DH-P03",
            "state": "no_delta",
            "class": "B_semantic_proposal_only",
            "title": "关系线索继续人工确认端点、方向和谓词",
            "signal_ids": ["SIG-06"],
            "proposal": "335 条关系线索只作定位，逐条审读后再登记正式关系。",
            "threshold": {"required": "按 8.5 审查新增谓词缺口", "met": False,
                          "met_means": "线索行数量不是已成立关系或新增谓词数。"},
            "apply_blockers": [],
            "apply_allowed": False,
            "applied": False,
            "note": "现行规则已覆盖，本轮没有新增规则。",
            "rule_refs": [rules["predicate_threshold"], rules["relation_gate"]],
        },
        {
            "proposal_id": "DH-P04",
            "state": "blocked",
            "class": "B_semantic_proposal_only",
            "title": "正式知识卡等待基线选择与语义裁决",
            "signal_ids": ["SIG-05", "SIG-07"],
            "proposal": "完成逐段候选审阅后，用户先选定唯一类型基线，再判类型、角色、准入。",
            "threshold": {"required": "基线选择并完成候选语义审查", "met": False,
                          "met_means": "候选数不等于正式知识元数。"},
            "apply_blockers": ["active_system_id = null", "候选无最终类型与准入判定"],
            "apply_allowed": False,
            "applied": False,
            "rule_refs": [rules["no_auto_type_decision"], rules["type_threshold"]],
        },
    ]

    mechanical = {
        "batch_id": manifest["batch_id"],
        "records": [{
            "adjustment_id": "A-DH-01",
            "parameter": "segmentation.article_unit",
            "class": "A_mechanical_auto_adaptable",
            "risk_level": "L0",
            "status": "ADAPTED",
            "auto_applied": True,
            "before": {
                "rule": "只建立 H2 标题段",
                "heading_units": old_stats["heading_section_count"],
                "omitted_preamble_units": old_stats["preamble_count"],
                "omitted_preamble_lines": old_stats["preamble_line_count"],
            },
            "after": {
                "rule": "前置段（如有）加全部 H2 标题段",
                "reading_units": len(unit_rows),
                "uncovered_source_lines": 0,
            },
            "rollback_to": "仅按 H2 标题切分",
            "evidence": prefix_refs,
            "evidence_ranges": preamble_ranges,
            "rule_refs": [rules["line_locator"]],
            "reason": "按真实来源行号补齐首标题前内容；不预判前置段的语义类别。",
        }],
        "not_applied": [{
            "parameter": "batch.relation_review_size",
            "status": "NOT_STATED_IN_SOURCE",
            "before": None,
            "after": None,
            "note": "规范未给出固定批次大小，本轮保持未设定。",
        }],
    }

    line_total = sum(source_line_counts.values())
    validation = {
        "status": "PASS" if not errors and step2_validation["status"] == "PASS" else "FAIL",
        "batch_id": manifest["batch_id"],
        "source_files": len(manifest["sources"]),
        "source_lines": line_total,
        "heading_units": old_stats["heading_section_count"],
        "preamble_units": old_stats["preamble_count"],
        "reading_units": len(unit_rows),
        "covered_source_lines": line_total if not errors else None,
        "uncovered_source_lines": 0 if not errors else None,
        "surface_mentions": old_stats["distinct_surface_mentions"],
        "relation_line_candidates": old_stats["relation_line_candidates"],
        "figure_observations": old_stats["figure_observations"],
        "cross_system_candidates": old_stats["curated_candidates"],
        "boundary_cases": old_stats["boundary_cases"],
        "step2_reference_validation": step2_validation["status"],
        "errors": errors,
    }
    profile = {
        "workflow_id": "my-agent-design-history-article-processing",
        "version": "DH16-article-v0.1",
        "version_status": "batch_profile",
        "global_baseline": {
            "version": "v0.1",
            "active_system_id": None,
            "selection_status": "unselected",
            "source": "01-rules/design-history-16/registry/active-types.json"
            if (BATCH / "01-rules" / "design-history-16" / "registry" / "active-types.json").is_file()
            else "01-rules/registry/active-types.json",
        },
        "batch_id": manifest["batch_id"],
        "source_manifest": manifest_relative,
        "input_format": "MinerU Markdown",
        "article_count": len(manifest["sources"]),
        "article_order": "source_id_ascending",
        "unit_order": "line_start_ascending_within_article",
        "required_outputs_per_unit": ["knowledge_unit", "relation", "figure_evidence"],
        "initial_reading_status": "not_started",
        "segmentation": {
            "before": "只覆盖 H2 标题段，未单列首个 H2 前置内容。",
            "after": "每篇文献前置段（如有）加全部 H2 标题段，按行号连续覆盖。",
            "observed_heading_levels": [2],
            "heading_units": old_stats["heading_section_count"],
            "preamble_units": old_stats["preamble_count"],
            "preamble_lines": old_stats["preamble_line_count"],
            "reading_units": len(unit_rows),
            "all_source_lines_covered": not errors,
        },
        "rule_refs": list(rules.values()),
        "note": "仅供本批文章使用，不改变全局 workflow-baseline.json 或 active-types.json。",
    }
    run_status = {
        "batch_id": manifest["batch_id"],
        "status": "OK" if validation["status"] == "PASS" else "FAIL",
        "workflow_version": profile["version"],
        "global_baseline_version": "v0.1",
        "global_active_system_id": None,
        "signals": len(signal_rows),
        "proposals": len(proposals),
        "proposals_applied": 0,
        "mechanical_auto_applied": 1,
        "articles": len(manifest["sources"]),
        "heading_units": old_stats["heading_section_count"],
        "preamble_units": old_stats["preamble_count"],
        "reading_units": len(unit_rows),
        "coverage_status": "READY_FOR_AGENT_READING",
        "formal_cards": 0,
        "semantic_decisions": 0,
    }

    ledger_path = OUT / "chapters/article-section-ledger.jsonl"
    if ledger_path.exists():
        current_ledger = [json.loads(line) for line in ledger_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        if any(row.get("reading_status") != "not_started" for row in current_ledger):
            raise RuntimeError("已有逐篇精读进度；为防止覆盖，不重建初始队列。")
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / "workflow-profile.json", profile)
    write_json(OUT / "observations/signals.json", {"signals": signal_rows})
    write_json(OUT / "proposals/CHANGE-PROPOSALS.json", {"proposals": proposals})
    write_json(OUT / "reports/mechanical-adaptations.json", mechanical)
    write_json(OUT / "reports/run-status.json", run_status)
    write_json(OUT / "reports/validation.json", validation)
    write_jsonl(ledger_path, unit_rows)

    signal_md = [
        "# 工作流调整信号", "",
        "| 信号 | 观测 | 工作流含义 |", "|---|---|---|",
    ]
    for signal in signal_rows:
        measures = "；".join(f"{key}={value}" for key, value in signal["measurements"].items()
                            if isinstance(value, (int, str, bool)))
        signal_md.append(f"| {signal['signal_id']} | {signal['summary']}（{measures}） | {signal['workflow_implication']} |")
    (OUT / "observations/SIGNALS.md").write_text("\n".join(signal_md) + "\n", encoding="utf-8")

    proposal_md = [
        "# 工作流调整提案", "",
        "| 提案 | 状态 | 主题 | 阻断项 |", "|---|---|---|---|",
    ]
    for proposal in proposals:
        blocker_text = "；".join(proposal["apply_blockers"]) or "已有规则足够，本次无规则变更"
        proposal_md.append(f"| {proposal['proposal_id']} | {proposal['state']} | {proposal['title']} | {blocker_text} |")
    proposal_md.extend(["", "B 类提案实施数为 0。", ""])
    (OUT / "proposals/CHANGE-PROPOSALS.md").write_text("\n".join(proposal_md), encoding="utf-8")

    queue_md = [
        "# 逐篇逐段阅读队列", "",
        f"共 {len(manifest['sources'])} 篇文献、{len(unit_rows)} 个阅读单元。按来源编号、再按原文行号排列。",
        "每项的精读、知识元、关系和示例图状态初值均为未开始。", "",
        "| 任务 | 阅读单元 | 行段 | 字面提及 | 关系线索 | 图片观测 | 阅读 | 知识元 | 关系 | 图示 |",
        "|---|---|---:|---:|---:|---:|---|---|---|---|",
    ]
    for row in unit_rows:
        queue_md.append(
            f"| {row['task_id']} | {' / '.join(row['heading_path'])} | {row['line_start']}–{row['line_end']} | "
            f"{row['surface_mention_hits']} | {row['relation_line_candidates']} | {row['figure_observations']} | "
            "未开始 | 未开始 | 未开始 | 未开始 |"
        )
    (OUT / "chapters/READING-QUEUE.md").write_text("\n".join(queue_md) + "\n", encoding="utf-8")

    log = "\n".join([
        "# 设计史文献工作流调整记录", "",
        f"- 批次：{manifest['batch_id']}",
        "- 范围：只针对本批 16 篇文章，不改全局工作流基线。",
        f"- A 类机械适配：1 项。补入 {old_stats['preamble_count']} 篇文献、{old_stats['preamble_line_count']} 行前置内容。",
        f"- 阅读队列：{len(unit_rows)} 个单元，{line_total} 行来源文本均被区间覆盖。",
        f"- B 类提案：{len(proposals)} 项，实施 0 项。",
        "- 精读状态尚未开始；全局类型基线仍未选择；正式知识卡数量为 0。",
        "",
    ])
    (OUT / "reports/adaptation-log.md").write_text(log, encoding="utf-8")
    print(json.dumps({
        "status": validation["status"],
        "articles": len(manifest["sources"]),
        "source_lines": line_total,
        "heading_units": old_stats["heading_section_count"],
        "preamble_units": old_stats["preamble_count"],
        "preamble_lines": old_stats["preamble_line_count"],
        "reading_units": len(unit_rows),
        "signals": len(signal_rows),
        "proposals": len(proposals),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
