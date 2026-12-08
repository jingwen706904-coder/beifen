#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三步 · 工作流适配的机械校验。

复现所有 SourceRef、重算所有观测值与门槛、检查授权门禁与状态诚实、检查覆盖台账与真实章节数一致。
PASS 只说明「可追溯 + 格式/状态合法」，不证明任何语义调整是正确的（B08、B10）。
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import adapt_workflow as aw

BASE = Path(__file__).resolve().parents[1]
ROOT = aw.ROOT
errors: list[str] = []
warnings: list[str] = []
stats: Counter = Counter()
PLACEHOLDER = re.compile(r"<[^>\n]{1,60}>|TODO|FIXME|TBD|待补")

ARTIFACTS = {
    "snapshot": "versions/workflow-v0.1.json",
    "signals": "observations/signals.json",
    "proposals": "proposals/CHANGE-PROPOSALS.json",
    "mechanical": "reports/mechanical-adaptations.json",
    "ledger": "chapters/ledger.json",
    "run_status": "reports/run-status.json",
}
OPTIONAL = {"approvals": "proposals/approvals.json", "v2": "versions/workflow-v0.2.json"}
MARKDOWN = ["observations/SIGNALS.md", "proposals/CHANGE-PROPOSALS.md",
            "reports/adaptation-log.md", "chapters/COVERAGE-LEDGER.md",
            "chapters/TASK-QUEUE.md"]


def err(where: str, msg: str) -> None:
    errors.append(f"[{where}] {msg}")


def load_artifacts() -> dict:
    data = {}
    for k, rel in ARTIFACTS.items():
        p = BASE / rel
        if not p.is_file():
            err(rel, "缺少必需产出")
            continue
        try:
            data[k] = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            err(rel, f"JSON 解析失败：{e}")
    for k, rel in OPTIONAL.items():
        p = BASE / rel
        if p.is_file():
            data[k] = json.loads(p.read_text(encoding="utf-8"))
    for rel in MARKDOWN:
        if not (BASE / rel).is_file():
            err(rel, "缺少人可读报告")
    return data


def collect_refs(node, where: str, out: list) -> None:
    if isinstance(node, dict):
        if {"path", "sha256", "line", "quote"} <= set(node):
            out.append((node, where))
            return
        for k, v in node.items():
            collect_refs(v, f"{where}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_refs(v, f"{where}[{i}]", out)


def collect_strings(node, where: str, out: list) -> None:
    if isinstance(node, str):
        out.append((node, where))
    elif isinstance(node, dict):
        for k, v in node.items():
            collect_strings(v, f"{where}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_strings(v, f"{where}[{i}]", out)


def check_ref(ref: dict, where: str) -> None:
    stats["refs_checked"] += 1
    rel = ref.get("path")
    if not rel:
        err(where, "SourceRef 缺 path")
        return
    try:
        d = aw.get_doc(rel)
    except FileNotFoundError:
        err(where, f"SourceRef 指向不存在的文件：{rel}")
        return
    if d.sha256 != ref.get("sha256"):
        err(where, f"sha256 不匹配：{rel}")
    line = ref.get("line")
    if not isinstance(line, int) or not (1 <= line <= d.n_lines):
        err(where, f"行号越界：{rel} L{line}")
        return
    if d.lines[line - 1] != ref.get("quote"):
        err(where, f"引文与磁盘第 {line} 行不一致：{rel}")


def check_all_refs(data: dict) -> None:
    for key, obj in data.items():
        refs: list = []
        collect_refs(obj, key, refs)
        for r, w in refs:
            check_ref(r, w)
    # 字符串中的占位符 / 伪路径
    for key, obj in data.items():
        ss: list = []
        collect_strings(obj, key, ss)
        for s, w in ss:
            # 真实章节 full.md 的目录页含 HTML 表格标签（<table>/<a id> 等），是逐字原文，
            # 不是占位符；先剔除合法 HTML 标签再扫描，仍保留对 <占位> 的检查。
            cleaned = re.sub(r"</?[A-Za-z][A-Za-z0-9]*(\s[^<>]*)?/?>", "", s)
            if PLACEHOLDER.search(cleaned):
                err(w, f"发现占位符或伪路径片段：{s[:90]!r}")


def check_version(data: dict) -> None:
    if "snapshot" not in data:
        return
    snap = data["snapshot"]
    raw = (BASE / "config/workflow-baseline.json").read_bytes()
    if snap.get("config_sha256") != hashlib.sha256(raw).hexdigest():
        err("snapshot", "config_sha256 与基线配置文件当前内容不一致")
    resolved, aerr, awarn = aw.resolve_anchors()
    for e in aerr:
        err("anchors", e)
    stored = {r["anchor_id"]: r for r in snap.get("resolved_rule_refs", [])}
    if len(stored) != len(resolved):
        err("snapshot", f"resolved_rule_refs 数量 {len(stored)} 与实时解析 {len(resolved)} 不一致")
    for aid, cur in resolved.items():
        r = stored.get(aid)
        if not r:
            err("snapshot", f"缺锚定 {aid}")
            continue
        for k in ("line", "quote", "sha256"):
            if r.get(k) != cur[k]:
                err("snapshot", f"{aid}.{k} 与磁盘实时解析不一致")
        stats["anchors_rechecked"] += 1
    stats["anchor_warnings"] = len(awarn)


def check_observations(data: dict) -> None:
    if "signals" not in data:
        return
    counts_now = aw.corpus_counts()
    stored_counts = data["signals"].get("corpus_counts", {})
    for k in ("card_files", "relation_records", "controlled_hits",
              "uncontrolled_candidates", "figure_observations", "zero_relation_cards"):
        if stored_counts.get(k) != counts_now.get(k):
            err("signals.corpus_counts", f"{k} 重算 {counts_now.get(k)} ≠ 记录 {stored_counts.get(k)}")
        stats["derived_metrics_rechecked"] += 1
    for s in data["signals"].get("signals", []):
        sid = s["signal_id"]
        for o in s.get("observations", []):
            if "derived" in o:
                m = o["metric"]
                if o["value"] != counts_now.get(m):
                    err(f"{sid}.{m}", f"派生观测重算 {counts_now.get(m)} ≠ 记录 {o['value']}")
            else:
                v, ok = aw.resolve_obs_value(o, {})
                if not ok:
                    err(f"{sid}.{o['json_path']}", "观测路径无法重算")
                elif v != o["value"]:
                    err(f"{sid}.{o['json_path']}", f"观测值重算 {v!r} ≠ 记录 {o['value']!r}")
            stats["observations_rechecked"] += 1
        for aid in s.get("rule_anchor_ids", []):
            if not any(r["anchor_id"] == aid for r in data.get("snapshot", {}).get("resolved_rule_refs", [])):
                err(f"{sid}.rule_anchor_ids", f"未解析的规则锚定 {aid}")
        stats["signals_checked"] += 1


def check_proposals(data: dict) -> None:
    if "proposals" not in data:
        return
    baseline = json.loads((BASE / "config/workflow-baseline.json").read_text(encoding="utf-8"))
    allowed = set(baseline["candidate_states_allowed"])
    P = data["proposals"]["proposals"]
    approvals = data.get("approvals", {}).get("approvals", [])
    for p in P:
        pid = p["proposal_id"]
        stats["proposals_checked"] += 1
        if p["state"] not in allowed:
            err(pid, f"非法候选状态 {p['state']}")
        if p.get("auto_apply_allowed"):
            err(pid, "B 类提案不得允许自动生效")
        if p.get("apply_allowed") and p.get("apply_blockers"):
            err(pid, "apply_allowed=True 却仍有阻断项")
        if not p.get("rule_refs"):
            err(pid, "缺规则锚定")
        if not p.get("threshold", {}).get("met_means"):
            err(pid, "缺门槛达成含义说明（避免达标被误读为可实施）")
        if p["state"] == "applied":
            a = next((x for x in approvals if x.get("proposal_id") == pid and x.get("result") == "AUTHORIZED"), None)
            if not a:
                err(pid, "状态为 applied 但无 AUTHORIZED 授权记录")
            elif p.get("applied_at") != a.get("generated_at"):
                err(pid, "applied_at 与授权记录时间不一致")
    if data["proposals"].get("applied_count") != sum(1 for p in P if p["state"] == "applied"):
        err("proposals.applied_count", "与提案实际状态不一致")
    if data["proposals"].get("apply_allowed_count") != sum(1 for p in P if p["apply_allowed"]):
        err("proposals.apply_allowed_count", "与提案实际可授权数不一致")

    # 门槛重算（只用真实第二/一步产物）
    gaps = json.loads((ROOT / aw.OBS_FILES["gaps"]).read_text(encoding="utf-8"))
    pools = {x["gap_kind"]: x for x in gaps["pools"]}
    stats_json = json.loads((ROOT / aw.OBS_FILES["unit_stats"]).read_text(encoding="utf-8"))
    reached = [x for x in pools["predicate_gaps"]["items"] if x["unit_count"] >= 5]
    formal = stats_json["formal_cards_written"]
    byid = {p["proposal_id"]: p for p in P}
    if "P-03" in byid and pools["unmapped_types"]["count"] != 6:
        warnings.append("P-03 记录的 6 项类型差异与当前 gaps.json 不同，请人工复核（不自动改提案）。")
    if "P-04" in byid:
        t = byid["P-04"]["threshold"]
        if t["met"] != bool(reached) or f"达标 {len(reached)} 项" not in t["observed"]:
            err("P-04", f"谓词门槛重算不一致：达标 {len(reached)} 项")
    if "P-07" in byid and byid["P-07"]["threshold"]["observed"] != f"{formal}/20":
        err("P-07", "20 KU 门槛计数与正式卡数不一致")
    stats["thresholds_rechecked"] += 3


def check_mechanical(data: dict) -> None:
    if "mechanical" not in data:
        return
    baseline = json.loads((BASE / "config/workflow-baseline.json").read_text(encoding="utf-8"))
    pmap = {p["param_key"]: p for p in baseline["parameters"]}
    m = data["mechanical"]
    auto = 0
    for r in m.get("records", []):
        k = r["param_key"]
        if k not in pmap or pmap[k]["class"] != "A_mechanical_auto_adaptable":
            err(f"mechanical.{k}", "A 类自动适配只允许作用于 A 类参数")
        for f in ("before", "after", "rollback_to", "reason", "rule_refs"):
            if f not in r:
                err(f"mechanical.{k}", f"缺 {f}")
        if r.get("auto_applied"):
            auto += 1
            if not r.get("evidence"):
                err(f"mechanical.{k}", "自动生效却无结构观测证据")
            if r.get("after") == r.get("before"):
                err(f"mechanical.{k}", "自动生效却无参数变化")
            if r.get("rollback_to") != r.get("before"):
                err(f"mechanical.{k}", "回滚值与 before 不一致")
        stats["mechanical_records_checked"] += 1
    if m.get("auto_applied_count") != auto:
        err("mechanical.auto_applied_count", f"记录 {m.get('auto_applied_count')} ≠ 实际 {auto}")
    dry = m.get("dry_run_probe", {})
    if dry.get("probe_is_chapter_source") is not False:
        err("mechanical.dry_run_probe", "dry-run 语料不得被当作章节来源")


def check_ledger(data: dict) -> None:
    if "ledger" not in data:
        return
    L = data["ledger"]
    inv = json.loads((ROOT / aw.CHAPTER_INVENTORY).read_text(encoding="utf-8"))
    fc = inv.get("file_count", 0)
    if L.get("chapter_file_count") != fc:
        err("ledger.chapter_file_count", "与 chapter-inventory.json 不一致")
    if fc == 0:
        if L.get("row_count") != 0 or L.get("rows"):
            err("ledger", "章节文件为 0 时覆盖台账必须为 0 行")
        if L.get("status") != "NO_INPUT":
            err("ledger.status", "无章节时应为 NO_INPUT")
        if not L.get("blockers"):
            err("ledger.blockers", "空转必须写明原因")
    for i, r in enumerate(L.get("rows", [])):
        for k in ("knowledge_unit", "relation", "figure_evidence", "status", "source_ref"):
            if k not in r:
                err(f"ledger.rows[{i}]", f"缺 {k}")
        stats["coverage_rows_checked"] += 1
    md = BASE / "chapters/COVERAGE-LEDGER.md"
    if md.is_file():
        md_rows = [l for l in md.read_text(encoding="utf-8").splitlines()
                   if re.match(r"^\|\s*\d+\s*\|", l)]
        if len(md_rows) != L.get("row_count"):
            err("COVERAGE-LEDGER.md", f"表格数据行 {len(md_rows)} ≠ ledger.row_count {L.get('row_count')}")
    tmd = BASE / "chapters/TASK-QUEUE.md"
    if tmd.is_file():
        tasks = len(re.findall(r"^## TASK-\d+", tmd.read_text(encoding="utf-8"), re.M))
        if tasks != L.get("row_count"):
            err("TASK-QUEUE.md", f"任务数 {tasks} ≠ 台账行数 {L.get('row_count')}")


def check_run_status(data: dict) -> None:
    if "run_status" not in data:
        return
    st = data["run_status"]
    checks = [
        ("signals", len(data.get("signals", {}).get("signals", []))),
        ("proposals", len(data.get("proposals", {}).get("proposals", []))),
        ("coverage_ledger_rows", data.get("ledger", {}).get("row_count")),
        ("mechanical_auto_applied", data.get("mechanical", {}).get("auto_applied_count")),
    ]
    for k, v in checks:
        if st.get(k) != v:
            err(f"run-status.{k}", f"记录 {st.get(k)} ≠ 实际 {v}")
    if st.get("proposals_applied") != sum(1 for p in data.get("proposals", {}).get("proposals", []) if p["state"] == "applied"):
        err("run-status.proposals_applied", "与提案实际状态不一致")
    if st.get("anchor_errors"):
        err("run-status.anchor_errors", "存在未解析规则锚定")
    if st.get("status") != "OK":
        err("run-status.status", "引擎未报告 OK")


def check_v2(data: dict) -> None:
    if "v2" not in data:
        return
    v2 = data["v2"]
    approvals = data.get("approvals", {}).get("approvals", [])
    for pid in v2.get("applied_proposals", []):
        if not any(a.get("proposal_id") == pid and a.get("result") == "AUTHORIZED" for a in approvals):
            err("workflow-v0.2", f"{pid} 无授权记录却写入新版本")
    if not (BASE / "versions/workflow-v0.1.json").is_file():
        err("workflow-v0.2", "基线 v0.1 必须保留，不得覆盖历史版本")


def report(result: str) -> str:
    out = ["# 第三步 · 工作流适配机械校验", "",
           f"- 结果：**{result}**",
           f"- 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
           f"- 错误：{len(errors)}；警告：{len(warnings)}", "",
           "## 检查统计", "", "| 项目 | 数量 |", "|---|---:|"]
    for k, v in sorted(stats.items()):
        out.append(f"| `{k}` | {v} |")
    out += ["", "## 错误", ""]
    out += [f"- {e}" for e in errors] or ["- 无。"]
    out += ["", "## 警告", ""]
    out += [f"- {w}" for w in warnings] or ["- 无。"]
    out += ["", "## 未校验（留给 Agent / 用户，不以 PASS 冒充）", "",
            "1. 提案本身是否合理、8.5 情形归纳是否恰当 —— 属 L2/L3 语义判断。",
            "2. 621 条关系是否成立、方向是否正确；140 条图观测是否真为示例图。",
            "3. 生效基线该选哪套体系；章节到位后逐小节提取结果是否正确。",
            "4. `applied` 授权的真实性：引擎只记录 CLI 显式标志，不校验调用者身份。", "",
            "依据：state-honesty「禁止把脚本检查通过解释为知识成立」；"
            "apply-gates「机械覆盖检查不能替代该判断」。", ""]
    return "\n".join(out)


def main() -> int:
    data = load_artifacts()
    check_all_refs(data)
    check_version(data)
    check_observations(data)
    check_proposals(data)
    check_mechanical(data)
    check_ledger(data)
    check_run_status(data)
    check_v2(data)
    result = "PASS" if not errors else "FAIL"
    payload = {
        "result": result,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scope": "只校验可追溯性、观测重算、授权门禁与状态诚实；不证明语义正确",
        "stats": dict(sorted(stats.items())),
        "error_count": len(errors), "warning_count": len(warnings),
        "errors": errors, "warnings": warnings,
        "not_checked": ["提案合理性", "关系成立与方向", "图示观测语义",
                        "基线选择", "CLI 授权调用者身份"],
    }
    (BASE / "reports/validation.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "reports/validation.md").write_text(report(result), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in (
        "result", "error_count", "warning_count", "stats")}, ensure_ascii=False, indent=2))
    if errors:
        for e in errors[:20]:
            print("  ERROR:", e, file=sys.stderr)
    return 0 if result == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
