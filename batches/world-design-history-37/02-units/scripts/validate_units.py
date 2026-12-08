#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent 第二步：卡级溯源 + 状态诚实校验（机械层）。

只回答「有出处、可复现、无伪造状态」，不回答「字段值是否正确、类型是否合理、
关系是否成立」——那些是 Agent 的语义职责（手册 L572、contracts/no-fabrication.md）。

用法：python -X utf8 validate_units.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import adapt_units as A

PLACEHOLDER = re.compile(r"<[^>\n]{1,80}>|TODO|待补|FIXME|\bTBD\b")
FORBIDDEN_DECISIONS = {"confirmed", "externally_verified", "admit"}


def collect_refs(node, out: list) -> None:
    if isinstance(node, dict):
        if {"path", "sha256", "line", "quote"} <= set(node):
            out.append(node)
        else:
            for v in node.values():
                collect_refs(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_refs(v, out)


def collect_values(node, path: str, out: list) -> None:
    """收集引擎自己写出的结构化值（排除 source_ref 原文），用于占位符检查。"""
    if isinstance(node, dict):
        if {"path", "sha256", "line", "quote"} <= set(node):
            return
        for k, v in node.items():
            collect_values(v, f"{path}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_values(v, f"{path}[{i}]", out)
    elif isinstance(node, str):
        out.append((path, node))


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    checked_refs = 0
    unique_lines: set[tuple[str, int]] = set()
    doc_cache: dict[str, A.Doc] = {}

    card_paths = sorted((A.CORPUS_UNITS).glob("*.json"))
    if not card_paths:
        errors.append("corpus/units/ 没有候选卡；请先运行 adapt_units.py --mode selftest")

    active = A.load_json(A.REG_DIR / "active-types.json")
    manifest = A.load_json(A.STEP2 / "source-manifest.json")
    vocab_path = next(v["path"] for v in manifest["controlled_vocabularies"])
    controlled, legacy, _ = A.load_predicates(vocab_path)
    controlled_set, legacy_set = set(controlled), set(legacy)
    reg_fields, _ = A.load_registry()

    cards = []
    for p in card_paths:
        try:
            c = A.load_json(p)
        except json.JSONDecodeError as e:
            errors.append(f"{p.name}: JSON 解析失败 {e}")
            continue
        cards.append(c)
        refs: list = []
        collect_refs(c, refs)
        for r in refs:
            checked_refs += 1
            key = (r["path"], r["line"])
            unique_lines.add(key)
            try:
                d = doc_cache.setdefault(r["path"], A.Doc(r["path"]))
            except FileNotFoundError as e:
                errors.append(f"{p.name}: {e}")
                continue
            if r["sha256"] != d.sha256:
                errors.append(f"{p.name}: 来源漂移 sha256 不符 {r['path']}")
            if not (1 <= r["line"] <= d.n_lines):
                errors.append(f"{p.name}: 行号越界 {r['path']} L{r['line']}")
                continue
            actual = d.line(r["line"])
            if actual != r["quote"]:
                errors.append(
                    f"{p.name}: 引文不可复现 {r['path']} L{r['line']} "
                    f"expected={r['quote'][:60]!r} actual={actual[:60]!r}"
                )

        # 结构完整性与状态诚实
        if c.get("mode") != "selftest":
            errors.append(f"{p.name}: mode 应为 selftest")
        if c.get("not_a_formal_card") is not True:
            errors.append(f"{p.name}: selftest 卡必须 not_a_formal_card=true")
        le = c.get("ledger_entry", {})
        if le.get("my_agent_decision") != "pending":
            errors.append(f"{p.name}: my_agent_decision 必须为 pending（脚本不判准入）")
        if le.get("my_agent_decision") in FORBIDDEN_DECISIONS:
            errors.append(f"{p.name}: 出现禁止的准入状态 {le.get('my_agent_decision')}")
        if c.get("system_binding", {}).get("active_system_id") != active.get("active_system_id"):
            errors.append(f"{p.name}: system_binding 与 active-types.json 不一致")

        # 关系层：不自动建边、不冒充本地资产、谓词必须真在受控表
        for r in c["layers"]["relation"]["records"]:
            if r.get("status") != "pending_agent_review":
                errors.append(f"{p.name}: 关系状态 {r.get('status')} 非 pending_agent_review")
            if r.get("target_local_asset") is not False:
                errors.append(f"{p.name}: 端点被标为本地资产，违反不伪造路径")
            for pred in r.get("controlled_vocab_hit", []):
                if pred not in controlled_set:
                    errors.append(f"{p.name}: 谓词 {pred} 不在 relation-types.yml 受控表")
            for pred in r.get("legacy_vocab_hit", []):
                if pred not in legacy_set:
                    errors.append(f"{p.name}: 谓词 {pred} 不在 legacy 表")
        for r in c["layers"]["relation"].get("frontmatter_relation_observations", []):
            if "source_ref" not in r:
                errors.append(f"{p.name}: frontmatter 关系观测缺少 source_ref")

        # 证据层：每条原文行都要可复现（上面已统一校验），且不得写伪路径结论
        for f in c["layers"]["evidence"]["figure_observations"]:
            if "source_ref" not in f:
                errors.append(f"{p.name}: 图观测缺少 source_ref")

        # 字段对齐：命中项必须真的在对应体系登记表中
        fa = c["field_alignment"]
        for sid, row in fa["per_system"].items():
            for n in row["hit"]:
                if n not in reg_fields[sid]:
                    errors.append(f"{p.name}: 字段 {n} 声称命中 {sid} 但登记表中不存在")
        for n in fa["unregistered_in_all_systems"]:
            if any(n in pool for pool in reg_fields.values()):
                errors.append(f"{p.name}: 字段 {n} 被误判为「四套体系都未登记」")

        # 占位符：只检查引擎自己写出的结构化值，源稿 quote 逐字复现即可
        # （examples.md 含合法 HTML 锚点 <a id=...></a>，不属于编造占位）
        values: list = []
        collect_values({k: v for k, v in c.items() if k != "layers"}, p.name, values)
        for where, text in values:
            if PLACEHOLDER.search(text):
                errors.append(f"{where}: 引擎写出的值含占位符 {text[:60]!r}")

    # 分类账 / 缺口池
    ledger = A.load_json(A.CORPUS / "ledger.json") if (A.CORPUS / "ledger.json").is_file() else {}
    gaps = A.load_json(A.CORPUS / "gaps.json") if (A.CORPUS / "gaps.json").is_file() else {}
    if ledger:
        if len(ledger.get("entries", [])) != len(cards):
            errors.append("ledger.json 条目数与卡数不一致")
        ds = ledger.get("decision_summary", {})
        if ds.get("admit", 0) != 0:
            errors.append("selftest 分类账出现 admit；pending 不得当作 admit")
        if ds.get("pending") != len(cards):
            errors.append("selftest 分类账 pending 数与卡数不一致")
        if ledger.get("not_a_formal_card") is not True:
            errors.append("ledger.json 未标注 not_a_formal_card")
    else:
        errors.append("缺少 ledger.json")

    if gaps:
        for pool in gaps.get("pools", []):
            if pool.get("status") != "in_pool":
                errors.append(f"缺口池 {pool.get('gap_kind')} 状态应为 in_pool，不得自动晋升")
            if pool.get("gap_kind") == "missing_evidence" and pool.get("count", 0) != 0:
                errors.append("missing_evidence 池非零")
    else:
        errors.append("缺少 gaps.json")

    # 正式卡库必须为空：selftest 不写入正式知识元
    formal = list(A.FORMAL_UNITS.glob("*.json")) if A.FORMAL_UNITS.is_dir() else []
    if formal:
        errors.append(f"正式卡库 units/ 出现 {len(formal)} 张卡；selftest 不得写正式卡")

    # ingest 入口状态：章节未交付时必须如实空转
    ingest_status = A.REPORTS / "ingest-status.json"

    # validation.json 是第三步 SourceRef 以 sha256 锚定的对象，必须可复现：
    # 运行时间只写入人读的 validation.md，不进入被锚定的 JSON。
    run_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "scope": "第二步 selftest 语料回读产出；机械校验，不含语义正确性判断",
        "cards": len(cards),
        "source_refs_checked": checked_refs,
        "unique_source_lines": len(unique_lines),
        "source_files": sorted({p for p, _ in unique_lines}),
        "controlled_predicates": len(controlled),
        "legacy_predicates": len(legacy),
        "formal_cards": len(formal),
        "ingest_status_present": ingest_status.is_file(),
        "errors": errors,
        "warnings": warnings,
        "not_checked": [
            "字段值是否符合来源语义",
            "类型判定是否正确",
            "关系方向与关系是否成立",
            "图示观测是否真为示例图",
        ],
    }
    A.dump_json(A.REPORTS / "validation.json", result)
    lines = [
        "# 第二步 · 校验报告", "",
        f"- 结论：**{result['status']}**",
        f"- 运行时间：{run_at}",
        f"- 范围：{result['scope']}",
        f"- 候选卡：{len(cards)}；SourceRef 校验：{checked_refs} 条（去重后 {len(unique_lines)} 个真实行）",
        f"- 受控谓词：{len(controlled)}；legacy：{len(legacy)}；正式卡库：{len(formal)} 张",
        f"- 错误：{len(errors)}；警告：{len(warnings)}", "",
        "## 校验项", "",
        "| 项 | 结果 |", "|---|---|",
        "| 每条引文回磁盘逐字复现 | " + ("通过" if not any("引文不可复现" in e for e in errors) else "失败") + " |",
        "| sha256 来源漂移 | " + ("通过" if not any("sha256" in e for e in errors) else "失败") + " |",
        "| 状态诚实（pending / 非 confirmed） | " + ("通过" if not any("状态" in e or "admit" in e for e in errors) else "失败") + " |",
        "| 关系端点不伪造本地资产 | " + ("通过" if not any("本地资产" in e for e in errors) else "失败") + " |",
        "| 字段命中回查登记表 | " + ("通过" if not any("登记表" in e for e in errors) else "失败") + " |",
        "| 缺口池不自动晋升 | " + ("通过" if not any("缺口池" in e for e in errors) else "失败") + " |",
        "| 正式卡库为空 | " + ("通过" if not formal else "失败") + " |",
        "", "## 未校验（必须由 Agent / 用户裁决）", "",
    ]
    lines += [f"- {x}" for x in result["not_checked"]]
    lines += ["", "> 机械 PASS **不等于**字段值正确、类型划分合理或关系成立（手册 L572）。", ""]
    if errors:
        lines += ["## 错误明细", ""] + [f"- {e}" for e in errors] + [""]
    (A.REPORTS / "validation.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
