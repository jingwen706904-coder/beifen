#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三步 · 工作流自动化适配引擎。

严格按手册 8.5 / L638 与副本 pipeline「五、自动化与风险」区分两类调整：

  A 类（L0 机械参数）：可有真实结构观测时自动适配，必须留 before/after/rollback 与证据；
  B 类（L2/L3 语义与规则）：只生成提案，绝不自动生效，必须 --approve 显式授权才可能 applied。

本脚本不读取任何未登记的章节、不生成具体知识元、不判类型、不判准入、不判关系。
所有规则行号在运行时从磁盘实时解析，不硬编码。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]          # 03-workflow
AGENT = BASE.parent                                  # my-agent
ROOT = AGENT.parent                                  # 知识库根

CONFIG = BASE / "config"
VERSIONS = BASE / "versions"
OBS_DIR = BASE / "observations"
PROP_DIR = BASE / "proposals"
CHAP_DIR = BASE / "chapters"
REPORTS = BASE / "reports"

MANIFEST = "知识蒸馏系统搭建手册(1).md"
EXAMPLES = "知识元分析/PNP-KU/examples.md"
CHAPTER_INVENTORY = "my-agent/sources/chapter-inventory.json"

OBS_FILES = {
    "active": "my-agent/01-types/registry/active-types.json",
    "type_validation": "my-agent/01-types/reports/validation.json",
    "unit_stats": "my-agent/02-units/reports/adaptation-stats.json",
    "unit_validation": "my-agent/02-units/reports/validation.json",
    "gaps": "my-agent/02-units/corpus/gaps.json",
    "ledger": "my-agent/02-units/corpus/ledger.json",
    "ingest_status": "my-agent/02-units/reports/ingest-status.json",
    "chapters": CHAPTER_INVENTORY,
    # 真实《世界设计史》到位后新增：第一/二步真实书产出，作为工作流调整的真实执行痕迹。
    "book_types": "my-agent/01-types/book-adaptation/registry/book-type-adaptation.json",
    "book_types_val": "my-agent/01-types/book-adaptation/reports/validation.json",
    "book_units": "my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json",
    "book_units_val": "my-agent/02-units/book-adaptation/reports/validation.json",
}

_DOCS: dict[str, "Doc"] = {}


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def dump_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def dump_md(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.rstrip() + "\n", encoding="utf-8")


class Doc:
    """磁盘上真实存在的文件；所有 SourceRef 由它生成。"""

    def __init__(self, rel: str):
        self.rel = rel
        self.path = ROOT / rel
        if not self.path.is_file():
            raise FileNotFoundError(f"source not on disk: {rel}")
        self.raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(self.raw).hexdigest()
        self.lines = self.raw.decode("utf-8").splitlines()
        self.n_lines = len(self.lines)

    def ref(self, line: int) -> dict:
        if not (1 <= line <= self.n_lines):
            raise IndexError(f"line out of range: {self.rel} L{line}")
        return {"path": self.rel, "sha256": self.sha256,
                "line": line, "quote": self.lines[line - 1]}

    def find(self, needle: str) -> tuple[int | None, int]:
        hits = [i + 1 for i, l in enumerate(self.lines) if needle in l]
        return (hits[0] if hits else None), len(hits)


def get_doc(rel: str) -> Doc:
    if rel not in _DOCS:
        _DOCS[rel] = Doc(rel)
    return _DOCS[rel]


# --------------------------------------------------------------------------- 规则锚定

def resolve_anchors() -> tuple[dict, list[str], list[str]]:
    cfg = load_json(CONFIG / "rule-sources.json")
    paths = {s["source_id"]: s["path"] for s in cfg["sources"]}
    resolved: dict[str, dict] = {}
    errors: list[str] = []
    warnings: list[str] = []
    for a in cfg["anchors"]:
        rel = paths.get(a["source_id"])
        if not rel:
            errors.append(f"{a['anchor_id']}: 未登记 source_id {a['source_id']}")
            continue
        try:
            d = get_doc(rel)
        except FileNotFoundError as e:
            errors.append(f"{a['anchor_id']}: {e}")
            continue
        line, count = d.find(a["needle"])
        if line is None:
            errors.append(f"{a['anchor_id']}: needle 在 {rel} 中未命中：{a['needle']!r}")
            continue
        if count > 1:
            warnings.append(f"{a['anchor_id']}: needle 在 {rel} 命中 {count} 处，取首处 L{line}，如实记 match_count。")
        resolved[a["anchor_id"]] = {
            **d.ref(line), "anchor_id": a["anchor_id"],
            "source_id": a["source_id"], "label": a["label"],
            "needle": a["needle"], "match_count": count,
        }
    return resolved, errors, warnings


def anchors(ids: list[str], resolved: dict) -> list[dict]:
    """返回精简引用（含真实行号与逐字原文）。"""
    return [{k: resolved[i][k] for k in ("anchor_id", "path", "sha256", "line", "quote", "label")}
            for i in ids if i in resolved]


# --------------------------------------------------------------------------- 观测

def observation(file: str, json_path: str, data: dict) -> dict:
    """观测值 + 该值在磁盘文件中的真实行号/逐字原文。

    先用 `"<key>": <value>` 精确定位该值的原行；值不可单行表示（如列表/长对象）时
    退回末级 key 的首次出现行，并把实际使用的 needle 与 match_count 一并记录。
    """
    value, ok = resolve_obs_value({"file": file, "json_path": json_path}, {file: data})
    if not ok:
        value = None
    d = get_doc(file)
    key = json_path.split(".")[-1].split("=")[-1].rstrip("]")
    value_needle = f'"{key}": {json.dumps(value, ensure_ascii=False)}'
    line, count = d.find(value_needle)
    needle = value_needle
    if line is None:
        needle = f'"{key}"'
        line, count = d.find(needle)
    if line is None:
        line, count = 1, 0
    return {"file": file, "json_path": json_path, "value": value,
            "ref": {**d.ref(line), "key": key, "needle": needle, "match_count": count,
                    "locator": "value_row" if needle == value_needle else "key_row"}}


def resolve_obs_value(o: dict, cache: dict) -> tuple[object, bool]:
    """按 json_path 重算观测值；校验器复用此函数保证口径一致。"""
    file, path = o["file"], o["json_path"]
    data = cache.get(file)
    if data is None:
        try:
            data = load_json(ROOT / file)
        except Exception:
            return None, False
        cache[file] = data
    try:
        if path.startswith("pools["):
            m = re.search(r"gap_kind=([^\]]+)\]", path)
            kind = m.group(1) if m else ""
            rest = path.split("].", 1)[1] if "]." in path else ""
            pool = next((p for p in data["pools"] if p.get("gap_kind") == kind), None)
            if pool is None:
                return None, False
            v = pool
            for k in rest.split(".") if rest else []:
                v = v[int(k)] if isinstance(v, list) else v[k]
            return v, True
        v = data
        for k in path.split("."):
            v = v[int(k)] if isinstance(v, list) else v[k]
        return v, True
    except (KeyError, IndexError, TypeError, ValueError):
        return None, False


def load_observations() -> tuple[dict, list[str]]:
    data, errors = {}, []
    for key, rel in OBS_FILES.items():
        try:
            data[key] = (get_doc(rel), load_json(ROOT / rel))
        except Exception as e:
            errors.append(f"{key}: {rel} -> {e}")
    return data, errors


def corpus_counts() -> dict:
    """从 18 张真实语料卡重算第一手统计（不是引用报告里的数字）。"""
    files = sorted((AGENT / "02-units/corpus/units").glob("*.json"))
    out = {"card_files": len(files), "relation_records": 0,
           "controlled_hits": 0, "uncontrolled_candidates": 0,
           "figure_observations": 0, "zero_relation_cards": 0,
           "types_observed": Counter()}
    for p in files:
        c = load_json(p)
        rel = c.get("layers", {}).get("relation", {})
        recs = rel.get("records", [])
        out["relation_records"] += len(recs)
        for r in recs:
            if r.get("controlled_vocab_hit"):
                out["controlled_hits"] += 1
            out["uncontrolled_candidates"] += len(r.get("uncontrolled_candidates", []))
        if not recs:
            out["zero_relation_cards"] += 1
        ev = c.get("layers", {}).get("evidence", {})
        out["figure_observations"] += len(ev.get("figure_observations", []))
        tv = c.get("layers", {}).get("metadata", {}).get("type_observation", {}).get("observed_type_value")
        if tv:
            out["types_observed"][str(tv)] += 1
    out["types_observed"] = dict(sorted(out["types_observed"].items()))
    return out


def derived_observation(metric: str, counts: dict) -> dict:
    return {"derived": "corpus_counts", "metric": metric, "value": counts[metric],
            "note": "由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。"}


def build_signals(obs: dict, counts: dict) -> list[dict]:
    sig: list[dict] = []

    def add(sid, kind, headline, observations, rule_ids, adj_class, risk, note=""):
        sig.append({"signal_id": sid, "kind": kind, "headline": headline,
                    "observations": observations, "rule_anchor_ids": rule_ids,
                    "adjustment_class": adj_class, "risk_level": risk, "note": note})

    def O(key, jp):
        d, data = obs[key]
        return observation(OBS_FILES[key], jp, data)

    add("SIG-01", "baseline_unset", "生效基线 active_system_id 仍为 null",
        [O("active", "active_system_id")], ["A09"], "B_semantic_proposal_only", "L2",
        "四套体系并列保存；脚本不替用户裁决。")
    add("SIG-02", "chapter_delivered_but_formal_cards_blocked",
        "真实章节已交付（file_count=45），发现台账已生成，但正式建卡仍 NO_INPUT",
        [O("chapters", "file_count"), O("ingest_status", "status"),
         O("ingest_status", "cards_written"), O("ingest_status", "chapter_file_count")],
        ["A05", "A14"], "B_semantic_proposal_only", "L2",
        "章节已交付且第一/二步已基于真实书跑通；正式建卡现被『基线未选 + Agent 语义裁决未做』阻塞，"
        "不再是『章节未交付』。本节随真实状态更新，不沿用旧观测。")
    add("SIG-03", "selftest_only", "18 张候选卡全部来自 selftest 语料回读，正式卡库 0 张",
        [O("unit_stats", "cards"), O("unit_stats", "formal_cards_written"),
         O("ledger", "decision_summary.pending"), O("ledger", "decision_summary.admit")],
        ["A16", "B09", "B14"], "B_semantic_proposal_only", "L2",
        "gaps.json 已声明 selftest 不计入正式门槛统计；pending 不是 admit。")
    add("SIG-04", "type_coverage_gap", "类型覆盖差异：6 项 type@system 无对应类型 id",
        [O("gaps", "pools[gap_kind=unmapped_types].count")],
        ["A09"], "B_semantic_proposal_only", "L3",
        "先入 Other 池；不得为单个案例新增类型。")
    add("SIG-05", "predicate_gap", "谓词缺口池 18 项，其中 2 项达到 ≥5 条再评估线",
        [O("gaps", "pools[gap_kind=predicate_gaps].count")],
        ["A11"], "B_semantic_proposal_only", "L3",
        "达标只意味着「再评估」，不是转正；且全部来自 selftest 单一语料文件。")
    add("SIG-06", "field_gap_zero", "字段缺口池 0 项",
        [O("gaps", "pools[gap_kind=unregistered_fields].count")],
        ["A10"], "B_semantic_proposal_only", "L2",
        "0 项不构成调整需求，写 no_delta 而不是制造提案。")
    add("SIG-07", "figure_field_observations", "图示相关字面观测 140 条，但四套体系均无「示例图」类型",
        [O("gaps", "pools[gap_kind=figure_field_observations].count"),
         derived_observation("figure_observations", counts)],
        ["A09"], "B_semantic_proposal_only", "L3",
        "字面匹配可能含非图示语境；按图示证据资产登记，不新造类型、不造图注与路径。")
    add("SIG-08", "relation_review_backlog", "关系记录 621 条，绝大多数仍待 Agent 判读",
        [derived_observation("relation_records", counts),
         derived_observation("controlled_hits", counts),
         derived_observation("uncontrolled_candidates", counts),
         derived_observation("zero_relation_cards", counts)],
        ["A20", "A24", "B06"], "A_mechanical_auto_adaptable", "L0",
        "批次大小属机械参数；关系是否成立属 L2，不自动判读。")
    sig[-1]["scope_note"] = ("本信号只用于机械批次参数观测；621 条关系是否成立属 L2 语义判断，"
                             "脚本不判读、不建边、不把受控谓词字面命中当成关系成立。")
    add("SIG-09", "discovery_threshold", "正式 KU 0 个，未达 20 KU 增量发现门槛",
        [O("unit_stats", "formal_cards_written")], ["A12"],
        "B_semantic_proposal_only", "L3", "0/20，不得触发发现。")
    add("SIG-10", "mechanical_validation_pass", "第一步与第二步机械校验均为 PASS",
        [O("type_validation", "result"), O("unit_validation", "status")],
        ["B08", "B10", "A22"], "C_locked_by_spec_or_user", "L0",
        "机械 PASS 不等于语义正确；本信号只用于状态诚实提示，不触发调整。")
    add("SIG-11", "real_book_type_adapted",
        "真实书第一步：15 类/字段逐字适配，2774 SourceRef PASS，仍是 discovery-only",
        [O("book_types", "status"), O("book_types_val", "status"),
         O("book_types_val", "stats.refs_ok")],
        ["A15", "A22"], "C_locked_by_spec_or_user", "L0",
        "真实章节到位后第一步已重做并 PASS；但 active_system_id 仍 null、语义未裁决，不自动选基线、不建卡。")
    add("SIG-12", "real_book_units_discovered",
        "真实书第二步：1034 段发现台账（10617 对象/5029 关系候选/649 图注），0 建卡",
        [O("book_units", "stats.segments"), O("book_units", "stats.objects"),
         O("book_units", "stats.relations"), O("book_units", "stats.figures"),
         O("book_units", "stats.cards_built"), O("book_units", "stats.semantic_decisions_made"),
         O("book_units_val", "status")],
        ["A15", "A16", "A20", "B10"], "B_semantic_proposal_only", "L2",
        "这是发现台账，不是精读结果：类型/角色/准入、关系端点与方向都需 Agent 逐段判读；"
        "pending 不是 admit，0 建卡 0 建边 0 语义裁决。")
    return sig


def fmt_value(v) -> str:
    if isinstance(v, list):
        return f"[{len(v)} 项]"
    return json.dumps(v, ensure_ascii=False)


def signals_md(sigs: list[dict], resolved: dict) -> str:
    out = ["# 第三步 · 工作流调整信号（全部来自真实产物）", "",
           f"> 生成时间：{stamp()}。每条信号的观测值、文件路径、行号与逐字原文见 `signals.json`。",
           "> 这些是**执行痕迹观测**，不是知识结论，也不是已实施的调整。", "",
           "| 信号 | 类别 | 观测摘要 | 调整类 | 风险级 | 规则依据 |", "|---|---|---|---|---|---|"]
    for s in sigs:
        vals = []
        for o in s["observations"]:
            v = o["value"]
            vals.append(f"{o.get('json_path') or o.get('metric')}={fmt_value(v)}")
        refs = ", ".join(f"{i}@{resolved[i]['path'].split('/')[-1]} L{resolved[i]['line']}"
                         for i in s["rule_anchor_ids"] if i in resolved)
        out.append(f"| `{s['signal_id']}` | {s['kind']} | {'; '.join(vals)} | "
                   f"{s['adjustment_class'].split('_')[0]} | {s['risk_level']} | {refs} |")
    out += ["", "## 逐条说明", ""]
    for s in sigs:
        out.append(f"### {s['signal_id']} · {s['headline']}")
        out.append("")
        out.append(f"- 判定：{s['note']}")
        if s.get("scope_note"):
            out.append(f"- 范围限定：{s['scope_note']}")
        out.append(f"- 调整类 / 风险级：`{s['adjustment_class']}` / `{s['risk_level']}`")
        out.append("- 观测（值 + 磁盘定位）：")
        for o in s["observations"]:
            label = o.get("json_path") or ("derived:" + o.get("metric", ""))
            if "ref" in o:
                r = o["ref"]
                out.append(f"  - `{label}` = `{o['value']}` ← `{r['path']}` L{r['line']} "
                           f"「{r['quote'].strip()[:110]}」")
            else:
                out.append(f"  - `{label}` = `{o['value']}` ← {o['note']}")
        out += ["- 规则依据："]
        for i in s["rule_anchor_ids"]:
            if i in resolved:
                r = resolved[i]
                out.append(f"  - `{i}` {r['label']} ← `{r['path']}` L{r['line']} 「{r['quote'].strip()[:110]}」")
        out.append("")
    out += ["## 口径声明", "",
            "- `02-units/corpus/` 全部为 selftest 语料回读，`not_a_formal_card = true`，**不计入 8.5 正式门槛统计**。",
            "- 关系记录数是逐张卡重算的第一手统计；`controlled_hits` 只表示谓词字面命中受控表，不表示关系成立。",
            "- 图观测是字面匹配，可能含非图示语境，需 Agent 逐条复核。", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- B 类提案

def proposal_refs(ids: list[str], resolved: dict) -> list[dict]:
    return anchors(ids, resolved)


def build_proposals(sigs: list[dict], obs: dict, counts: dict, resolved: dict) -> list[dict]:
    gaps = obs["gaps"][1]
    pool = {p["gap_kind"]: p for p in gaps["pools"]}
    pred_items = pool["predicate_gaps"]["items"]
    reached = [x for x in pred_items if x["unit_count"] >= 5]
    formal = obs["unit_stats"][1]["formal_cards_written"]
    sigmap = {s["signal_id"]: s for s in sigs}

    def base(pid, title, situation, rule_ids, signal_ids, risk, state, reason,
             threshold, change, affects):
        return {
            "proposal_id": pid, "title": title, "adjustment_class": "B_semantic_proposal_only",
            "risk_level": risk, "situation": situation,
            "rule_refs": proposal_refs(rule_ids, resolved),
            "signal_ids": signal_ids,
            "signal_evidence": [sigmap[s]["observations"] for s in signal_ids if s in sigmap],
            "threshold": threshold, "state": state, "state_reason": reason,
            "proposed_change": change, "affects": affects,
            "auto_apply_allowed": False, "applied_at": None, "authorized_by": None,
        }

    P = []
    P.append(base(
        "P-01", "选定生效基线后锁定类型/字段映射", "8.5 规则变化 → 同步文档与证据规则",
        ["A08", "A09", "B12"], ["SIG-01"], "L2",
        "blocked", "active_system_id = null；这是用户裁决项，脚本不得代选（A09 不裁决、B12 需用户确认）。",
        {"basis": "用户显式确认", "observed": "null", "required": "一套体系或用户写明的混合规则", "met": False},
        "由用户指定 active_system_id（或写明混合规则），随后锁定 02-units 的字段对齐口径并同步契约文档。",
        ["my-agent/01-types/registry/active-types.json", "my-agent/02-units/README.md",
         "my-agent/contracts/four-step-contract.md"]))
    ch_count = obs["chapters"][1]["file_count"]
    P.append(base(
        "P-02", "章节到位后按章→节→小节登记与切分（已完成 discovery 层）",
        "8.5 新来源 → 先登记 → 转写检查 → 阅读提炼",
        ["A05", "A13", "A14", "A15"], ["SIG-02", "SIG-12"], "L2",
        "candidate",
        f"chapter-inventory.json file_count = {ch_count}，真实章节已登记；第一/二步已按章→节→小节生成"
        "发现台账（1034 段）。discovery 层已完成，但语义精读与正式建卡仍待基线 + Agent 裁决。",
        {"basis": "真实章节文件存在", "observed": f"{ch_count} 个已登记章节文件",
         "required": "≥1 个已登记章节文件", "met": ch_count >= 1},
        "保持发现台账；下一步由 Agent 逐段语义精读，登记 source_id / work_id / 独立性组后走正式建卡。",
        ["my-agent/sources/chapter-inventory.json", "my-agent/03-workflow/chapters/COVERAGE-LEDGER.md",
         "my-agent/03-workflow/chapters/TASK-QUEUE.md",
         "my-agent/02-units/book-adaptation/chapters/CHAPTER-DISCOVERY.md"]))
    P.append(base(
        "P-03", "类型覆盖差异只入 Other 池，不新增类型", "8.5 类型/子类新增 → 攒够同类再涌现",
        ["A09", "B07"], ["SIG-04", "SIG-03"], "L3",
        "candidate", "6 项差异全部来自 selftest 语料；门槛按正式运行统计，当前不计入且不得为单个案例新增。",
        {"basis": "攒够同类再涌现；不得为单个案例新增", "observed": "6 项（selftest，不计正式统计）",
         "required": "正式运行中同类对象攒够后由 Agent 判定同类性", "met": False},
        "保留四套并列体系，不合并、不补英文 id；差异交第四步边界审查，由用户裁决。",
        ["my-agent/01-types/registry/（四套并列，本步不修改）", "my-agent/04-boundary/"]))
    P.append(base(
        "P-04", "谓词缺口达标项只进入「再评估」，不自动转正", "8.5 谓词缺口 → ≥5 条或跨 3 来源再评估",
        ["A11", "A20", "B06"], ["SIG-05", "SIG-03"], "L3",
        "needs_evidence",
        f"{len(reached)} 项达到 ≥5 条（{', '.join(x['predicate'] + '=' + str(x['unit_count']) for x in reached) or '无'}），"
        "但全部来自同一 selftest 语料文件、未经 Agent 语义复核；「再评估」≠ 转正，且不得自动建边。",
        {"basis": "≥5 条或跨 3 来源再评估", "observed": f"{len(pred_items)} 项，达标 {len(reached)} 项，跨来源数 1",
         "required": "达标后由 Agent 逐条语义复核 + 用户裁决", "met": bool(reached)},
        "把达标谓词列为待复核清单，交第四步；不写回 relation-types.yml、不自动建关系。",
        ["COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml（只读，不修改）",
         "my-agent/04-boundary/"]))
    P.append(base(
        "P-05", "字段缺口 0 项：无需调整", "8.5 字段缺口 → ≥5 个对象再转正",
        ["A10"], ["SIG-06"], "L2",
        "no_delta", "0 项，不构成调整需求；不制造空提案、不固定生成空队列（automation-risk-policy Output contract）。",
        {"basis": "攒够 ≥5 个对象再转正", "observed": "0 项", "required": "≥5 个对象", "met": False},
        "保持现状。", []))
    P.append(base(
        "P-06", "示例图维持「图示证据资产」登记，不新增类型", "8.5 类型/子类新增 + 第一步真实观测",
        ["A09", "B07"], ["SIG-07"], "L3",
        "no_delta", "四套体系均无「示例图」类型；140 条是字面观测且可能含非图示语境。不得为单张图新增类型。",
        {"basis": "不得为单个案例新增；反复出现结构性需求再入池", "observed": "140 条字面观测（未逐条语义复核）",
         "required": "正式精读中出现可复现的结构性需求", "met": False},
        "维持 `figure.registration = evidence_asset_not_new_type`；若章节精读反复出现无法表达的情形，记入第四步缺口池。",
        ["my-agent/03-workflow/config/workflow-baseline.json 的 figure.registration（本步不修改）",
         "my-agent/04-boundary/"]))
    P.append(base(
        "P-07", "增量发现保持未触发", "第九章攒批：新增/修改 KU 攒够 20 个",
        ["A12", "B07"], ["SIG-09"], "L3",
        "deferred", f"正式 KU {formal} 个，未达 20 门槛；发现是纯语义推理，不能由脚本触发。",
        {"basis": "攒够 20 个新 KU 触发一次增量发现", "observed": f"{formal}/20",
         "required": "20", "met": formal >= 20},
        "保持未触发；正式建卡后按计数重新观测。", ["N11"]))
    P.append(base(
        "P-08", "规则同步：把第三步已实现的机械流程写入契约（事实同步，非规则变更）",
        "8.5 规则变化 → 同步 README / pipeline / quality 及相关证据规则",
        ["A08", "A06", "B13", "B14"], ["SIG-10"], "L2",
        "candidate", "文档同步是事实记录；未经用户确认，不得把本提案或任何 B 类建议记为 implemented。",
        {"basis": "用户确认采纳后才升级规则", "observed": "本次交付已同步文档，未改动任何既有语义规则",
         "required": "用户显式确认", "met": False},
        "更新 README / 四步契约 / SKILL 中的第三步状态描述；不改类型、字段、谓词、准入规则。",
        ["my-agent/README.md", "my-agent/contracts/four-step-contract.md",
         "my-agent/skills/03-adapt-workflow/SKILL.md"]))
    P.append(base(
        "P-09", "真实书 discovery 层纳入 8.2 阅读提炼流程，语义精读仍待 Agent",
        "8.2 切分→逐段读→发现对象；8.5 规则变化同步文档",
        ["A04", "A15", "A06", "A08"], ["SIG-12", "SIG-11"], "L2",
        "candidate",
        "第一/二步已用真实章节跑通 discovery（1034 段/10617 对象候选），工具链稳定；"
        "但手册 8.2 的『判新/旧→过闸门→建卡』属语义任务，脚本不做，不能把发现台账当成已精读。",
        {"basis": "真实章节 discovery 已跑通且校验 PASS", "observed": "1034 段、34040 SourceRef PASS、0 建卡",
         "required": "Agent 逐段语义精读 + 用户确认基线后走正式建卡", "met": True},
        "在契约/SKILL 记录 discovery 已完成、语义精读待办；不修改任何类型/字段/准入规则。",
        ["my-agent/contracts/four-step-contract.md", "my-agent/skills/02-adapt-units/SKILL.md",
         "my-agent/02-units/book-adaptation/README.md"]))
    P.append(base(
        "P-10", "正式建卡 blocker 由『章节未交付』更新为『基线未选 + 语义裁决未做』",
        "8.5 规则变化 → 同步状态描述；先报告后回写",
        ["A17", "A18", "B10", "A08"], ["SIG-02", "SIG-01"], "L2",
        "candidate",
        "真实章节已交付，旧文案『章节未交付』已与事实不符；ingest-status.json 由生成器重跑后已只剩真实阻塞项"
        "『基线未选』。语义精读未做体现在 book-adaptation 的 discovery-only 状态。此处只提案同步状态描述，"
        "不自行改 active_system_id、不建卡。",
        {"basis": "状态诚实：blockers 须与磁盘真实状态一致", "observed": "file_count=45，cards_written=0，active_system_id=null",
         "required": "用户确认同步文案 + 选定基线", "met": True},
        "更新 ingest-status.json / 契约 / SKILL 中 blocker 表述；不改任何语义规则、不回写派生状态。",
        ["my-agent/02-units/reports/ingest-status.json",
         "my-agent/contracts/four-step-contract.md", "my-agent/skills/03-adapt-workflow/SKILL.md"]))

    # 门槛「达成」只说明量化条件，不等于可实施。逐条写清授权阻断项，避免把达标误读为转正。
    for p in P:
        b: list[str] = []
        if p["state"] in ("blocked", "deferred", "no_delta", "applied", "rejected"):
            b.append(f"候选状态 `{p['state']}` 不允许 apply")
        if not p["threshold"]["met"]:
            b.append("8.5 量化门槛未达成")
        if p["proposal_id"] == "P-04":
            b.append("达标只到「再评估」线；未经 Agent 逐条语义复核与用户裁决，不得实施")
            p["threshold"]["met_means"] = "仅表示达到「再评估」条件，不表示谓词可转正或提案可实施"
        else:
            p["threshold"]["met_means"] = "表示达到该情形的量化门槛；仍不替代语义复核与用户授权"
        if p["proposal_id"] in ("P-01", "P-03", "P-08"):
            b.append("需用户显式确认采纳（B12 / B13）")
        if p["proposal_id"] == "P-02":
            b.append("discovery 层完成不等于语义精读完成：需 Agent 逐段判类型/角色/准入与用户确认基线，脚本不自动建卡")
        if p["proposal_id"] in ("P-09", "P-10"):
            b.append("真实书 discovery 是事实记录；语义精读、基线选定与状态回写均需 Agent + 用户显式确认，B 类不自动生效")
        p["apply_blockers"] = b
        p["apply_allowed"] = not b
    return P


def proposals_md(P: list[dict]) -> str:
    out = ["# 第三步 · 工作流调整提案（B 类：不自动生效）", "",
           f"> 生成时间：{stamp()}。全部提案 `auto_apply_allowed = false`。",
           "> 状态词沿用 wf-router「统一候选边界」，不新造状态。",
           "> **未经 `--mode apply --proposal <id> --approve` 显式授权，任何提案都不得置为 `applied`。**", "",
           "| 提案 | 情形 | 状态 | 风险 | 门槛达成 | 可授权 | 核心理由 |", "|---|---|---|---|---|---|---|"]
    for p in P:
        out.append(f"| `{p['proposal_id']}` {p['title']} | {p['situation']} | `{p['state']}` | "
                   f"{p['risk_level']} | {'是' if p['threshold']['met'] else '否'} | "
                   f"{'是' if p['apply_allowed'] else '否'} | {p['state_reason'][:70]} |")
    out += ["", f"> 当前可授权提案：**{sum(1 for p in P if p['apply_allowed'])}** 条。"
            "门槛达成 ≠ 可实施；达标只到「再评估」线的提案仍需 Agent 语义复核与用户裁决。", "",
            "## 逐条详情", ""]
    for p in P:
        out += [f"### {p['proposal_id']} · {p['title']}", "",
                f"- 调整类：`{p['adjustment_class']}`；风险级：`{p['risk_level']}`；状态：`{p['state']}`",
                f"- 触发情形：{p['situation']}",
                f"- 门槛：{p['threshold']['basis']}；观测 `{p['threshold']['observed']}`；"
                f"要求 `{p['threshold']['required']}`；达成 = `{p['threshold']['met']}`",
                f"- 达成含义：{p['threshold']['met_means']}",
                f"- 可授权：`{p['apply_allowed']}`；阻断项：" +
                ("；".join(p["apply_blockers"]) or "无"),
                f"- 状态理由：{p['state_reason']}",
                f"- 提议变更（**未实施**）：{p['proposed_change']}",
                f"- 影响范围：{', '.join('`'+a+'`' for a in p['affects']) or '无'}",
                "- 规则依据（真实行号 + 逐字原文）："]
        for r in p["rule_refs"]:
            out.append(f"  - `{r['anchor_id']}` {r['label']} ← `{r['path']}` L{r['line']} 「{r['quote'].strip()[:110]}」")
        out.append("")
    out += ["## 门禁", "",
            "1. 机械参数调整属 L0，见 `reports/mechanical-adaptations.json`；语义/规则调整属 L2/L3，只进本提案。",
            "2. 门槛未达、状态为 `blocked` / `deferred` / `no_delta` 的提案，即使带 `--approve` 也会被拒绝。",
            "3. 授权记录写入 `proposals/approvals.json`，生成新版本快照（不覆盖 v0.1），并写 `versions/CHANGELOG.md`。",
            "4. 引擎无法分辨 CLI 调用者身份，只能记录「显式授权标志」；这不是身份凭证。", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- A 类机械适配

def parsed_full_md(pdf_path: Path) -> Path | None:
    """章节 PDF -> 同卷 *_解析结果/<stem>/full.md（UTF-8 解析文本）。

    真实书目录名是『世界设计史I_解析结果 / 世界设计史II_解析结果』，
    把章节切分目录名的后缀替换而非整段改名；PDF 只登记存在，不在这里解码。
    """
    vol = pdf_path.parent.name.replace("_章节切分", "_解析结果")
    cand = pdf_path.parent.parent / vol / pdf_path.stem / "full.md"
    return cand if cand.is_file() else None


def probe_structure(rel: str) -> dict:
    """只统计真实文件的标题层级与行区间，不读取内容语义。"""
    d = get_doc(rel)
    heads = []
    for i, l in enumerate(d.lines, 1):
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", l)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    levels = Counter(lv for _, lv, _ in heads)
    spans = []
    for idx, (ln, lv, title) in enumerate(heads):
        end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else d.n_lines
        spans.append({"line": ln, "level": lv, "title": title,
                      "body_start": ln + 1, "body_end": end,
                      "line_span": max(0, end - ln)})
    sample = [d.ref(h[0]) for h in heads[:3]]
    return {"path": rel, "sha256": d.sha256, "total_lines": d.n_lines,
            "heading_count": len(heads), "heading_level_counts": {str(k): v for k, v in sorted(levels.items())},
            "observed_levels": sorted(levels), "segments": spans, "sample_refs": sample}


def mechanical_adaptation(chapter_probe: dict | None, resolved: dict) -> dict:
    baseline = load_json(CONFIG / "workflow-baseline.json")
    pmap = {p["param_key"]: p for p in baseline["parameters"]}
    records = []

    key = "segmentation.heading_levels"
    before = pmap[key]["value"]
    if chapter_probe is None:
        records.append({
            "param_key": key, "class": "A_mechanical_auto_adaptable",
            "status": "NO_INPUT", "auto_applied": False,
            "before": before, "after": before, "rollback_to": before,
            "reason": "chapter-inventory.json file_count = 0，没有真实章节结构可观测；不猜测层级、不沿用旧观测。",
            "evidence": [], "rule_refs": anchors(["A14", "B04", "B10"], resolved),
        })
    else:
        after = chapter_probe["observed_levels"]
        records.append({
            "param_key": key, "class": "A_mechanical_auto_adaptable",
            "status": "ADAPTED" if after != before else "NO_CHANGE",
            "auto_applied": after != before,
            "before": before, "after": after, "rollback_to": before,
            "reason": "按真实章节标题层级分布适配；只改机械切分参数，不改任何类型/字段/谓词语义。",
            "evidence": chapter_probe["sample_refs"] + [
                {"path": chapter_probe["path"], "sha256": chapter_probe["sha256"],
                 "line": 1, "quote": get_doc(chapter_probe["path"]).lines[0]}],
            "rule_refs": anchors(["A14", "B04", "B10"], resolved),
        })

    key2 = "batch.relation_review_size"
    records.append({
        "param_key": key2, "class": "A_mechanical_auto_adaptable",
        "status": "NOT_STATED_IN_SOURCE", "auto_applied": False,
        "before": None, "after": None, "rollback_to": None,
        "reason": "规范未给出批次大小；保持 null，不编造数值。章节到位后可按真实小节数机械计算建议值，仍不触碰语义。",
        "evidence": [], "rule_refs": anchors(["A01", "B09"], resolved),
    })

    dry = probe_structure(EXAMPLES)
    return {
        "generated_at": stamp(),
        "chapter_structure_probe": chapter_probe if chapter_probe else {"status": "NOT_AVAILABLE", "reason": "无已登记章节文件"},
        "dry_run_probe": {
            "probe_is_chapter_source": False,
            "note": "用真实存在的 examples.md 验证 A 类结构探测算法可运行；它不是设计史章节，其统计不用于正式参数。",
            "dry_run_would_change": dry["observed_levels"] != before,
            "dry_run_verdict": "该语料标题层级与引擎默认值一致，算法判定 NO_CHANGE；验证的是「探测 + 判定」能运行，不是章节适配结果。",
            **{k: v for k, v in dry.items() if k != "segments"},
            "segment_count": len(dry["segments"]),
        },
        "records": records,
        "auto_applied_count": sum(1 for r in records if r["auto_applied"]),
        "note": "A 类 = L0 机械工作，允许自动化但必须留痕可回滚；B 类一律见 proposals/，不自动生效。",
    }


def adaptation_log_md(mech: dict, P: list[dict]) -> str:
    out = ["# 第三步 · 工作流调整记录", "",
           f"> 生成时间：{stamp()}。本文件据实记录**已发生**的调整，不把建议写成已实施。", "",
           "## 1. A 类：机械参数适配（L0，允许自动，但留痕可回滚）", "",
           f"- 本次自动生效条目：**{mech['auto_applied_count']}** 条。", ""]
    for r in mech["records"]:
        out += [f"### `{r['param_key']}` — `{r['status']}`", "",
                f"- 自动生效：`{r['auto_applied']}`；before = `{r['before']}`；after = `{r['after']}`；回滚值 = `{r['rollback_to']}`",
                f"- 理由：{r['reason']}",
                f"- 证据条数：{len(r['evidence'])}；规则依据：" +
                ", ".join(f"`{a['anchor_id']}` L{a['line']}" for a in r["rule_refs"]), ""]
    cp = mech["chapter_structure_probe"]
    if cp.get("status") == "NOT_AVAILABLE":
        out += ["- 章节结构探测：`NOT_AVAILABLE`（无已登记章节文件），因此**没有**基于章节的自动调整。", ""]
    dry = mech["dry_run_probe"]
    out += ["- 算法 dry-run（非章节语料）：`" + dry["path"] + "`，"
            f"共 {dry['heading_count']} 个标题、层级 {dry['heading_level_counts']}、{dry['segment_count']} 个切分段。"
            f"{dry['dry_run_verdict']}", "",
            "## 2. B 类：语义 / 规则调整提案（L2/L3，不自动生效）", "",
            "| 提案 | 状态 | 门槛达成 | 是否实施 |", "|---|---|---|---|"]
    for p in P:
        out.append(f"| `{p['proposal_id']}` {p['title']} | `{p['state']}` | "
                   f"{'是' if p['threshold']['met'] else '否'} | 否（applied_at = null） |")
    out += ["", f"本期 **{sum(1 for p in P if p['state'] == 'applied')} 条 B 类提案被实施**；"
            f"当前可授权 **{sum(1 for p in P if p['apply_allowed'])}** 条。任何规则变化都需用户显式授权（A17/A18/B12/B13），"
            "且门槛达成只到「再评估」线，不等于转正。", "",
            "## 3. 修改后必做（A06）", "",
            "本轮未改动 01-types / 02-units 的任何规则或数据，因此不触发注册表重跑；"
            "如后续有 B 类提案获授权并改动类型注册表，必须回到第一步重跑 `adapt_types.py` + `validate_types.py`，"
            "再跑 `validate_units.py` 与 `validate_workflow.py`。", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- 覆盖台账

def build_coverage_ledger(resolved: dict) -> dict:
    inv = load_json(ROOT / CHAPTER_INVENTORY)
    files = inv.get("files", [])
    real = []
    for f in files:
        rel = f.get("path") or f.get("name")
        if not rel:
            continue
        p = ROOT / rel
        if not p.is_file():
            continue
        if p.suffix.lower() == ".pdf":
            parsed = parsed_full_md(p.resolve())
            if parsed is None:
                continue
            rel = Path(os.path.relpath(parsed, ROOT)).as_posix()
        if rel not in real:
            real.append(rel)
    rows = []
    if real:
        for rel in real:
            probe = probe_structure(rel)
            for s in probe["segments"]:
                path_parts = []
                stack = {}
                # 用同一份标题列表重建 heading_path
                for seg in probe["segments"]:
                    stack[seg["level"]] = seg["title"]
                    for lv in list(stack):
                        if lv > seg["level"]:
                            del stack[lv]
                    if seg is s:
                        path_parts = [stack[k] for k in sorted(stack)]
                        break
                d = get_doc(rel)
                rows.append({
                    "source_path": rel, "heading_path": path_parts,
                    "chapter": path_parts[0] if path_parts else None,
                    "section": path_parts[1] if len(path_parts) > 1 else None,
                    "subsection": path_parts[-1] if path_parts else None,
                    "line_start": s["body_start"], "line_end": s["body_end"],
                    "knowledge_unit": "not_started", "relation": "not_started",
                    "figure_evidence": "not_started", "status": "not_started",
                    "source_ref": d.ref(s["line"]),
                })
        status = "READY_FOR_AGENT_READING"
        blockers = []
    else:
        status = "NO_INPUT"
        blockers = [
            "sources/chapter-inventory.json file_count = 0；两个章节切分目录 exists=false。",
            "用户说明第三步才交付设计史章节；本步不打开、不提取、不补造任何章节内容。",
        ]

    ledger = {
        "generated_at": stamp(), "status": status,
        "source_inventory": CHAPTER_INVENTORY,
        "chapter_file_count": inv.get("file_count", 0),
        "real_chapter_files_used": real,
        "rows": rows, "row_count": len(rows), "blockers": blockers,
        "required_outputs": ["knowledge_unit", "relation", "figure_evidence"],
        "granularity": "subsection",
        "note": "三类产出状态恒为 not_started，直到 Agent 逐小节精读并登记；脚本不代写任何提取结果。"
                "示例「第 2 章 美索不达米亚」只是用户给出的粒度说明，不是已存在的台账行。",
        "rule_refs": anchors(["A14", "A15", "A16", "B10"], resolved),
    }
    return ledger


def ledger_md(L: dict) -> str:
    out = ["# 第三步 · 章 → 节 → 小节覆盖台账", "",
           f"> 生成时间：{stamp()}；状态：`{L['status']}`；"
           f"已登记章节文件：{L['chapter_file_count']}；实际使用：{len(L['real_chapter_files_used'])}；"
           f"**小节行数：{L['row_count']}**", "",
           "| # | 章 | 节 | 小节 | 来源文件 | 行区间 | 知识元 | 知识关系 | 示例图 | 状态 | 溯源 |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(L["rows"], 1):
        s = r["source_ref"]
        out.append(f"| {i} | {r['chapter'] or '—'} | {r['section'] or '—'} | {r['subsection'] or '—'} | "
                   f"`{r['source_path']}` | L{r['line_start']}–L{r['line_end']} | "
                   f"{r['knowledge_unit']} | {r['relation']} | {r['figure_evidence']} | `{r['status']}` | "
                   f"L{s['line']} |")
    if not L["rows"]:
        out += ["", "> **当前 0 行。** 没有交付任何章节，因此不写出任何章名、节名或小节名；"
                "「美索不达米亚」只是用户在需求中举的粒度例子，未被登记为真实小节。", "",
                "### 空转原因（如实记录）", ""]
        for b in L["blockers"]:
            out.append(f"- {b}")
        out += ["", "### 章节到位后的执行顺序", "",
                "1. 重跑 `sources/scan_chapter_sources.py` 登记真实文件名（不打开内容）；",
                "2. 登记 `source_id / work_id / 独立性组`；",
                "3. 本引擎按 `#/##/###` 逐层切分，为每个**最细层级小节**生成一行（不抽样、不漏节）；",
                "4. `chapters/TASK-QUEUE.md` 生成逐小节精读任务单；",
                "5. Agent 按提示词 1/2/3 逐小节提取知识元、知识关系、示例图，三类各自带来源定位；",
                "6. 每行三格状态从 `not_started` 改为实际状态，且必须能回查到原文行。", ""]
    out += ["## 硬约束", "",
            "- 逐小节精读，禁止整章粗读后一次性概括（用户要求 U1/U2/U4）。",
            "- 每小节三类产出齐全（U3）；来源没说的不写、引文逐字、图不存在不造图注（U5）。",
            "- 覆盖检查是机械信号，不能替代 Agent 语义裁决（B10）。", ""]
    return "\n".join(out)


def task_queue_md(L: dict, resolved: dict) -> str:
    out = ["# 第三步 · 逐小节精读任务单", "",
           f"> 生成时间：{stamp()}；任务数：**{L['row_count']}**", "",
           "每小节必须单独执行，不允许合并概括。三类产出各自带来源定位。", ""]
    if not L["rows"]:
        out += ["**当前 0 个任务（NO_INPUT）。** 章节未交付，不生成任何任务、不预写提取结果。", "",
                "空转依据：" + "；".join(L["blockers"]), ""]
    for i, r in enumerate(L["rows"], 1):
        s = r["source_ref"]
        out += [f"## TASK-{i:03d} · {' / '.join(x for x in r['heading_path'] if x)}", "",
                f"- 来源：`{r['source_path']}` L{r['line_start']}–L{r['line_end']}；标题原文 L{s['line']}「{s['quote'].strip()}」",
                "- [ ] 逐段读，列出「有名字且有陈述」的对象（名称 / 行号 / 来源陈述原文，不改写）",
                "- [ ] 消歧 → 角色 → 类型 → 准入四问，写分类账 admit / pending / reject",
                "- [ ] 知识元：建卡或补卡，四层各带来源定位",
                "- [ ] 知识关系：两端点 / 谓词 / 时间·角色·范围限定 / 证据 / 判读状态",
                "- [ ] 示例图：图号 / 图注原文 / 所示对象 / 页行定位 / 关联卡 / 资产路径（无则写「未核」）",
                "- [ ] 回写本行三格状态并跑 `validate_units.py` + `validate_workflow.py`", ""]
    out += ["## 规则依据", ""]
    for i in ("A14", "A15", "A16", "A19", "A22", "B10"):
        if i in resolved:
            r = resolved[i]
            out.append(f"- `{i}` {r['label']} ← `{r['path']}` L{r['line']}")
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------- 版本快照

def write_version_snapshot(resolved: dict) -> dict:
    cfg = load_json(CONFIG / "workflow-baseline.json")
    raw = (CONFIG / "workflow-baseline.json").read_bytes()
    snap = {
        "workflow_id": cfg["workflow_id"], "version": cfg["version"],
        "version_status": "baseline", "generated_at": stamp(),
        "config_path": "my-agent/03-workflow/config/workflow-baseline.json",
        "config_sha256": hashlib.sha256(raw).hexdigest(),
        "config": cfg,
        "resolved_rule_refs": [resolved[k] for k in sorted(resolved)],
        "applied_proposals": [],
        "note": "基线快照：所有 anchor_id 已解析为磁盘实时行号与逐字原文。历史版本不覆盖，后续版本另存新文件。",
    }
    dump_json(VERSIONS / "workflow-v0.1.json", snap)
    return snap


# --------------------------------------------------------------------------- 授权 apply

def apply_proposal(pid: str, approve: bool, P: list[dict], resolved: dict) -> dict:
    log = {"generated_at": stamp(), "proposal_id": pid, "approve_flag": approve, "result": "DENIED", "reason": ""}
    target = next((p for p in P if p["proposal_id"] == pid), None)
    if not target:
        log["reason"] = f"未找到提案 {pid}"
    elif not approve:
        log["reason"] = "缺少 --approve 显式授权标志；按 A17/A18 先报告不回写。"
    elif not target.get("apply_allowed", False):
        log["reason"] = "存在授权阻断项：" + "；".join(target.get("apply_blockers", ["未记录阻断项"]))
    elif not target["threshold"]["met"]:
        log["reason"] = "门槛未达成（8.5），不得授权通过。"
    elif target["state"] in ("blocked", "deferred", "no_delta", "applied", "rejected"):
        log["reason"] = f"当前状态 `{target['state']}` 不允许 apply。"
    else:
        log["result"] = "AUTHORIZED"
        log["reason"] = "门槛达成且状态允许；引擎记录显式授权标志，不校验调用者身份。"
        log["authorization_source"] = "cli_explicit_--approve"
        log["identity_caveat"] = "引擎无法分辨 CLI 调用者身份；记录的是显式授权标志，不是身份凭证。"
        approvals_path = PROP_DIR / "approvals.json"
        approvals = load_json(approvals_path) if approvals_path.exists() else {"approvals": []}
        approvals["approvals"] = [a for a in approvals["approvals"] if a.get("proposal_id") != pid]
        approvals["approvals"].append(log)
        approvals["note"] = "只追加/替换同 id 记录，不伪造历史授权。"
        dump_json(approvals_path, approvals)

        v1 = load_json(VERSIONS / "workflow-v0.1.json")
        v2 = {
            **{k: v for k, v in v1.items() if k != "note"},
            "version": "v0.2", "version_status": "derived_from_v0.1",
            "generated_at": stamp(), "derived_from": "workflow-v0.1.json",
            "applied_proposals": [pid],
            "changes": [{"proposal_id": pid, "title": target["title"],
                         "proposed_change": target["proposed_change"],
                         "rule_refs": target["rule_refs"]}],
            "note": "由显式授权生成的新版本；v0.1 保留不覆盖（P8）。此版本只记录变更意图，不自动改写 01-types / 02-units 数据。",
        }
        dump_json(VERSIONS / "workflow-v0.2.json", v2)
        ch = VERSIONS / "CHANGELOG.md"
        prev = ch.read_text(encoding="utf-8") if ch.exists() else "# 工作流版本变更记录\n"
        prev += (f"\n## {stamp()} · v0.2\n\n- 授权提案：`{pid}` {target['title']}\n"
                 f"- 授权方式：CLI 显式 `--approve`（不校验调用者身份）\n"
                 f"- 变更：{target['proposed_change']}\n"
                 "- 基线 v0.1 保留，未覆盖；未自动改写类型注册表或知识元卡。\n")
        dump_md(ch, prev)
    # 追加授权日志（含被拒绝的尝试，不删除）
    lp = REPORTS / "authorization-log.md"
    old = lp.read_text(encoding="utf-8") if lp.exists() else "# 授权尝试日志\n\n> 拒绝与成功都如实记录，不删除历史。\n"
    old += f"\n- {log['generated_at']} · `{pid}` · `--approve={approve}` · **{log['result']}** — {log['reason']}\n"
    dump_md(lp, old)
    return log


# --------------------------------------------------------------------------- main

def run(resolved: dict, anchor_errors: list[str], anchor_warnings: list[str]) -> dict:
    if anchor_errors:
        raise RuntimeError("规则锚定解析失败，拒绝生成产出：" + " | ".join(anchor_errors))

    obs, obs_errors = load_observations()
    if obs_errors:
        raise RuntimeError("观测文件缺失，拒绝生成产出：" + " | ".join(obs_errors))

    counts = corpus_counts()
    sigs = build_signals(obs, counts)
    P = build_proposals(sigs, obs, counts, resolved)

    # 重跑不得抹掉已有授权历史：把已授权提案同步回 applied 状态。
    ap_path = PROP_DIR / "approvals.json"
    approvals = load_json(ap_path)["approvals"] if ap_path.exists() else []
    authorized = {a["proposal_id"]: a for a in approvals if a.get("result") == "AUTHORIZED"}
    for p in P:
        if p["proposal_id"] in authorized:
            a = authorized[p["proposal_id"]]
            p["state"] = "applied"
            p["applied_at"] = a["generated_at"]
            p["authorized_by"] = a.get("authorization_source", "cli_explicit_--approve")
            p["apply_allowed"] = False
            p["apply_blockers"].append("已授权实施（applied），不可重复 apply")
    applied_count = sum(1 for p in P if p["state"] == "applied")
    apply_allowed_count = sum(1 for p in P if p["apply_allowed"])

    inv = load_json(ROOT / CHAPTER_INVENTORY)
    chapter_probe = None
    # 结构探测只吃 UTF-8 解析文本 full.md；PDF 是二进制原文，只登记存在，不在这里解码。
    # 真实书交付在 Desktop/世界设计史，chapter-inventory 的 path 以 ../ 相对 my-agent 的 ROOT。
    real_chapters = []
    for f in inv.get("files", []):
        rel = f.get("path") or f.get("name")
        if not rel or not (ROOT / rel).is_file():
            continue
        if Path(rel).suffix.lower() != ".pdf":
            if rel not in real_chapters:
                real_chapters.append(rel)
            continue
        parsed = parsed_full_md((ROOT / rel).resolve())
        if parsed is not None:
            # 真实书在知识库之外，用 relpath 生成 ../世界设计史/... 相对路径
            prel = Path(os.path.relpath(parsed, ROOT)).as_posix()
            if prel not in real_chapters:
                real_chapters.append(prel)
    if real_chapters:
        # 结构探测要选真正的章节正文：目录是 HTML 表格、序只有 1 个标题，
        # 二者都不能代表真实书籍层级。选『markdown 标题数最多』的章节作为结构样本，
        # 只统计标题层级与行区间，不读语义（A 类机械观测）。
        probe_rel = None
        best_count = -1
        for cand in real_chapters:
            try:
                p = probe_structure(cand)
            except Exception:
                continue
            cnt = p.get("heading_count", 0)
            if cnt > best_count:
                best_count = cnt
                probe_rel, merged = cand, p
        if probe_rel is not None and best_count > 0:
            merged["probe_file_count"] = len(real_chapters)
            merged["probe_source_kind"] = "utf8_parsed_full_md"
            merged["probe_selected_reason"] = "chapter_with_max_markdown_headings（跳过目录页与序；只统计结构，不读语义）"
            chapter_probe = merged

    mech = mechanical_adaptation(chapter_probe, resolved)
    L = build_coverage_ledger(resolved)
    snap = write_version_snapshot(resolved)

    dump_json(OBS_DIR / "signals.json", {
        "generated_at": stamp(), "anchor_warnings": anchor_warnings,
        "corpus_counts": counts, "signals": sigs,
        "note": "信号 = 真实执行痕迹观测，不是知识结论；不计入 8.5 正式门槛的 selftest 数据已单列说明。"})
    dump_md(OBS_DIR / "SIGNALS.md", signals_md(sigs, resolved))
    dump_json(PROP_DIR / "CHANGE-PROPOSALS.json", {
        "generated_at": stamp(), "proposals": P,
        "auto_applied_count": 0, "applied_count": applied_count,
        "apply_allowed_count": apply_allowed_count,
        "note": "B 类提案；默认全部未获授权、未实施。见 proposals/approvals.json（若存在）。"})
    dump_md(PROP_DIR / "CHANGE-PROPOSALS.md", proposals_md(P))
    dump_json(REPORTS / "mechanical-adaptations.json", mech)
    dump_md(REPORTS / "adaptation-log.md", adaptation_log_md(mech, P))
    dump_json(CHAP_DIR / "ledger.json", L)
    dump_md(CHAP_DIR / "COVERAGE-LEDGER.md", ledger_md(L))
    dump_md(CHAP_DIR / "TASK-QUEUE.md", task_queue_md(L, resolved))

    status = {
        "generated_at": stamp(), "stage": 3, "status": "OK",
        "anchors_resolved": len(resolved), "anchor_errors": anchor_errors,
        "anchor_warnings": anchor_warnings,
        "signals": len(sigs), "proposals": len(P),
        "proposals_applied": applied_count,
        "proposals_apply_allowed": apply_allowed_count,
        "mechanical_auto_applied": mech["auto_applied_count"],
        "workflow_version": snap["version"],
        "chapter_file_count": inv.get("file_count", 0),
        "coverage_ledger_rows": L["row_count"],
        "coverage_status": L["status"],
        "corpus_counts": counts,
        "blockers": L["blockers"],
        "note": "本步未生成任何《世界设计史》知识元、未改动 01-types / 02-units 的规则与数据。",
    }
    dump_json(REPORTS / "run-status.json", status)
    return status


def main() -> int:
    ap = argparse.ArgumentParser(description="第三步：工作流自动化适配引擎")
    ap.add_argument("--mode", choices=["run", "chapters", "apply", "anchors", "library", "library-check"], default="run")
    ap.add_argument("--proposal", default=None, help="apply 模式的提案 id")
    ap.add_argument("--approve", action="store_true", help="显式授权标志；不校验调用者身份")
    args = ap.parse_args()
    if args.mode in {"library", "library-check"}:
        command = [sys.executable, "-B", "-X", "utf8", str(BASE / "实源工作流" / "workflow.py")]
        if args.mode == "library-check":
            command.append("--check")
        return subprocess.run(command).returncode

    resolved, errors, warnings = resolve_anchors()
    if args.mode == "anchors":
        print(json.dumps({"resolved": len(resolved), "errors": errors, "warnings": warnings},
                         ensure_ascii=False, indent=2))
        return 1 if errors else 0
    if args.mode == "chapters":
        L = build_coverage_ledger(resolved)
        dump_json(CHAP_DIR / "ledger.json", L)
        dump_md(CHAP_DIR / "COVERAGE-LEDGER.md", ledger_md(L))
        dump_md(CHAP_DIR / "TASK-QUEUE.md", task_queue_md(L, resolved))
        print(json.dumps({"status": L["status"], "rows": L["row_count"]}, ensure_ascii=False))
        return 0
    if args.mode == "apply":
        if not args.proposal:
            print("DENIED: --mode apply 需要 --proposal <id>")
            return 2
        pp = PROP_DIR / "CHANGE-PROPOSALS.json"
        if not pp.exists():
            print("DENIED: 尚无提案文件，请先 --mode run")
            return 2
        P = load_json(pp)["proposals"]
        log = apply_proposal(args.proposal, args.approve, P, resolved)
        print(json.dumps(log, ensure_ascii=False, indent=2))
        return 0 if log["result"] == "AUTHORIZED" else 3

    try:
        st = run(resolved, errors, warnings)
    except RuntimeError as e:
        print("FAIL:", e)
        return 1
    print(json.dumps({k: st[k] for k in (
        "status", "anchors_resolved", "anchor_errors", "anchor_warnings", "signals",
        "proposals", "proposals_applied", "proposals_apply_allowed",
        "mechanical_auto_applied", "workflow_version",
        "chapter_file_count", "coverage_ledger_rows", "coverage_status")},
        ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
