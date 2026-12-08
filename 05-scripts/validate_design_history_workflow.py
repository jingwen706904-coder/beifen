"""Validate the batch workflow queue, evidence anchors and non-applied proposals."""
import hashlib
import json
from pathlib import Path

BATCH = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
KB = DESKTOP / "知识库"
OUT = BATCH / "04-processing/workflow/design-history-16"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def resolve_source(relative):
    for path in (DESKTOP / relative, KB / relative):
        if path.is_file():
            return path
    raise FileNotFoundError(relative)


def main():
    errors = []
    verified_refs = 0

    def verify_ref(ref, where):
        nonlocal verified_refs
        try:
            path = resolve_source(ref["path"])
            raw = path.read_bytes()
            lines = raw.decode("utf-8-sig").splitlines()
            if hashlib.sha256(raw).hexdigest() != ref["sha256"]:
                errors.append(f"SHA-256 不符：{where}")
                return
            line = ref["line"]
            if not isinstance(line, int) or line < 1 or line > len(lines):
                errors.append(f"行号越界：{where}")
                return
            if ref["quote"] not in lines[line - 1]:
                errors.append(f"原文锚点不匹配：{where}")
                return
            verified_refs += 1
        except (KeyError, OSError, UnicodeError) as exc:
            errors.append(f"来源无法复核：{where}: {exc}")

    manifest_path = next(
        path for path in (
            BATCH / "02-sources" / "design-history-16" / "source-manifest.json",
            BATCH / "02-sources" / "source-manifest.json",
        ) if path.is_file()
    )
    manifest = load_json(manifest_path)
    profile = load_json(OUT / "workflow-profile.json")
    ledger = load_jsonl(OUT / "chapters/article-section-ledger.jsonl")
    signals = load_json(OUT / "observations/signals.json")["signals"]
    proposals = load_json(OUT / "proposals/CHANGE-PROPOSALS.json")["proposals"]
    mechanical = load_json(OUT / "reports/mechanical-adaptations.json")
    old_stats = load_json(BATCH / "03-knowledge/candidates/design-history-16/stats.json")
    step2_validation = load_json(BATCH / "04-processing/reports/design-history-16/step-2-discovery/validation.json")
    sources = {source["source_id"]: source for source in manifest["sources"]}

    unit_ids = set()
    by_source = {source_id: [] for source_id in sources}
    for index, task in enumerate(ledger):
        if task["task_id"] in unit_ids:
            errors.append(f"重复任务 ID：{task['task_id']}")
        unit_ids.add(task["task_id"])
        by_source[task["source_id"]].append(task)
        if task["source_id"] not in sources:
            errors.append(f"任务来源不在清单中：{task['task_id']}")
            continue
        for endpoint in ("start_source_ref", "end_source_ref"):
            verify_ref(task[endpoint], f"ledger[{index}].{endpoint}")
        allowed_reading = {"已逐节精读", "已识别为书目区", "结构标题已核", "已核对仓储元数据"}
        if task.get("reading_status") not in allowed_reading:
            errors.append(f"阅读状态无效或未完成：{task['task_id']}")
        if not task.get("close_reading_report"):
            errors.append(f"缺少逐篇精读报告链接：{task['task_id']}")
        if task.get("formal_card_built") or task.get("formal_edge_built"):
            errors.append(f"逐篇审查不得生成未授权的正式卡或关系边：{task['task_id']}")

    total_lines = 0
    for source_id, source in sources.items():
        path = DESKTOP / source["source_path"]
        if not path.is_file():
            errors.append(f"输入文献丢失：{source['source_path']}")
            continue
        raw = path.read_bytes()
        lines = raw.decode("utf-8-sig").splitlines()
        total_lines += len(lines)
        if hashlib.sha256(raw).hexdigest() != source["sha256"]:
            errors.append(f"输入文献指纹变化：{source['source_path']}")
        tasks = sorted(by_source[source_id], key=lambda row: row["line_start"])
        cursor = 1
        for task in tasks:
            if task["line_start"] != cursor:
                errors.append(f"覆盖有间断：{source_id}，预期第 {cursor} 行，实际第 {task['line_start']} 行")
            if task["line_end"] < task["line_start"]:
                errors.append(f"区间无效：{task['task_id']}")
            cursor = task["line_end"] + 1
        if cursor != len(lines) + 1:
            errors.append(f"文献末尾未纳入队列：{source_id}，共 {len(lines)} 行，队列止于 {cursor - 1}")

    for index, signal in enumerate(signals):
        for ref_index, ref in enumerate(signal.get("source_refs", [])):
            verify_ref(ref, f"signals[{index}].source_refs[{ref_index}]")
        for ref_index, ref in enumerate(signal.get("rule_refs", [])):
            verify_ref(ref, f"signals[{index}].rule_refs[{ref_index}]")
    for index, proposal in enumerate(proposals):
        if proposal["applied"] or proposal["apply_allowed"]:
            errors.append(f"B 类提案不应自动生效：{proposal['proposal_id']}")
        for ref_index, ref in enumerate(proposal.get("rule_refs", [])):
            verify_ref(ref, f"proposals[{index}].rule_refs[{ref_index}]")
    for index, record in enumerate(mechanical["records"]):
        for ref_index, ref in enumerate(record["evidence"]):
            verify_ref(ref, f"mechanical.records[{index}].evidence[{ref_index}]")
        for ref_index, ref in enumerate(record["rule_refs"]):
            verify_ref(ref, f"mechanical.records[{index}].rule_refs[{ref_index}]")

    applied = mechanical["records"]
    if len(applied) != 1 or not applied[0]["auto_applied"]:
        errors.append("应只有一项已留痕的 A 类机械适配")
    if profile["global_baseline"]["active_system_id"] is not None:
        errors.append("批次工作流不得替用户选择全局类型基线")
    if not profile["segmentation"]["all_source_lines_covered"]:
        errors.append("工作流配置未标记完整行覆盖")
    if step2_validation["status"] != "PASS":
        errors.append("第二步来源与候选复核尚未通过")
    if len(ledger) != profile["segmentation"]["reading_units"]:
        errors.append("阅读队列数量与工作流配置不一致")
    if old_stats["section_count"] != profile["segmentation"]["reading_units"]:
        errors.append("第二步分段数量与工作流队列不一致")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "source_files": len(sources),
        "source_lines": total_lines,
        "reading_units": len(ledger),
        "preamble_units": sum(task["unit_kind"] == "document_preamble" for task in ledger),
        "signals": len(signals),
        "proposals": len(proposals),
        "applied_semantic_proposals": sum(proposal["applied"] for proposal in proposals),
        "verified_source_refs": verified_refs,
        "errors": errors,
    }
    path = OUT / "reports/validation.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
