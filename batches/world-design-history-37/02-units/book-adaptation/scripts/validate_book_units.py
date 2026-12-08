#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二步机械校验器：逐条回磁盘复现 SourceRef + 真实计数重算 + 状态诚实检查。

用法：python -X utf8 validate_book_units.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
ADAPT = HERE.parent.parent
UNITS = ADAPT.parent
AGENT = UNITS.parent
KB = AGENT.parent
ROOT = KB.parent
REG = ADAPT / "registry"
CHAPTERS = ADAPT / "chapters"
REPORTS = ADAPT / "reports"
OUT = REG / "book-unit-adaptation.json"

errors: list[str] = []
stats: Counter = Counter()
refs_per_file: dict[str, int] = {}


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


_cache: dict[str, list[str]] = {}
_sha: dict[str, str] = {}


def lines_of(rel: str) -> list[str]:
    if rel not in _cache:
        p = ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(f"路径不存在：{rel}")
        raw = p.read_bytes()
        _sha[rel] = hashlib.sha256(raw).hexdigest()
        _cache[rel] = raw.decode("utf-8").splitlines()
    return _cache[rel]


def verify_ref(ref: dict, loc: str) -> None:
    stats["refs"] += 1
    rel, ln, quote = ref.get("path"), ref.get("line"), ref.get("quote")
    if not isinstance(rel, str) or not isinstance(ln, int) or not isinstance(quote, str):
        check(False, f"{loc}: SourceRef 结构不全")
        return
    try:
        lines = lines_of(rel)
    except Exception as e:
        check(False, f"{loc}: 路径不可读 {rel} :: {e}")
        return
    if not (1 <= ln <= len(lines)):
        check(False, f"{loc}: 行号越界 {rel}:{ln}")
        return
    line = lines[ln - 1].strip()
    if quote not in line:
        check(False, f"{loc}: 引文无法复现 {rel}:{ln} :: {quote[:60]!r}")
        return
    if "sha256" in ref and ref["sha256"] != _sha.get(rel):
        check(False, f"{loc}: sha256 不符 {rel}")
        return
    if "key" in ref:
        key, value = ref.get("key"), ref.get("value")
        j = json.dumps(value, ensure_ascii=False)
        ok = ((value is None and "null" in line) or j in line or str(value) in line)
        check(ok, f"{loc}: key/value 无法复现 {rel}:{ln} :: {key}={value}")
    stats["reproduced"] += 1
    refs_per_file[rel] = refs_per_file.get(rel, 0) + 1


def walk_refs(node, loc: str) -> None:
    if isinstance(node, dict):
        if {"path", "line", "quote"} <= set(node):
            verify_ref(node, loc)
        for k, v in node.items():
            walk_refs(v, f"{loc}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_refs(v, f"{loc}[{i}]")


def main() -> int:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    stats.clear()

    # 全局逐条复现
    walk_refs(data, "$")

    segs = data["segments"]
    objs = data["objects"]
    rels = data["relations"]
    figs = data["figures"]
    cov = data["coverage"]
    rules = data["rules"]
    st = data["stats"]

    # 真实计数重算
    check(segs["row_count"] == len(segs["rows"]), "segments.row_count 与实际不符")
    check(objs["object_count"] == len(objs["objects"]), "objects.object_count 与实际不符")
    check(rels["relation_candidate_count"] == len(rels["rows"]), "relations 计数不符")
    check(figs["figure_count"] == len(figs["rows"]), "figures 计数不符")
    check(cov["row_count"] == len(cov["rows"]), "coverage.row_count 与实际不符")
    check(st["segments"] == segs["row_count"], "stats.segments 不符")
    check(st["objects"] == objs["object_count"], "stats.objects 不符")
    check(st["relations"] == rels["relation_candidate_count"], "stats.relations 不符")
    check(st["figures"] == figs["figure_count"], "stats.figures 不符")

    # 规则锚定真实计数
    check(len(rules["types"]) == 15, "手册类型未解析出 15 类")
    check(len(rules["anchors"]) == 15, "规则锚定非 15 条")
    check(rules["predicates"]["controlled_count"] == len(rules["predicates"]["controlled"]),
          "谓词计数不符")
    check("related_to" not in rules["predicates"]["controlled"], "受控表出现禁用谓词 related_to")
    check("associated_with" not in rules["predicates"]["controlled"], "受控表出现禁用谓词 associated_with")

    # 状态诚实
    check(st["cards_built"] == 0, "不得建卡")
    check(st["edges_built"] == 0, "不得建边")
    check(st["figure_cards_built"] == 0, "不得建图卡")
    check(st["semantic_decisions_made"] == 0, "不得做语义裁决")
    check(st["active_system_id"] is None, "不得替用户选基线")
    check(st["status"] == "DISCOVERY_ONLY_NO_CARDS", "状态不是 DISCOVERY_ONLY_NO_CARDS")
    check(all(o["admitted"] is False and o["card_built"] is False for o in objs["objects"]),
          "有对象被标为 admitted/card_built")
    check(all(o["semantic_decision"] == "pending_agent_review" for o in objs["objects"]),
          "对象语义裁决状态不是 pending")
    check(all(r["verdict"] == "pending_agent_review" and r["edge_built"] is False and
              r["subject"] is None and r["predicate"] is None and r["object"] is None and
              r["direction"] is None for r in rels["rows"]),
          "有关系候选被填写了端点/谓词/方向或已建边")
    check(all(f["figure_card_built"] is False for f in figs["rows"]), "有图注被建成图卡")

    # 覆盖台账一致
    by_seg_obj = Counter(o["segment_id"] for o in objs["objects"])
    by_seg_rel = Counter(r["segment_id"] for r in rels["rows"])
    by_seg_fig = Counter(f["segment_id"] for f in figs["rows"] if f["segment_id"])
    checks = 0
    for r in cov["rows"]:
        sid = r["segment_id"]
        check(r["knowledge_units"] == by_seg_obj[sid], f"台账知识元计数不符 {sid}")
        check(r["knowledge_relations"] == by_seg_rel[sid], f"台账关系计数不符 {sid}")
        check(r["example_figures"] == by_seg_fig[sid], f"台账示例图计数不符 {sid}")
        checks += 1
    check(checks == segs["row_count"], "覆盖台账行数不等于段数")

    # 产出文件存在性
    for p in (REG / "book-unit-adaptation.json", REG / "source-manifest.json",
              REG / "BOOK-UNIT-INDEX.md", CHAPTERS / "CHAPTER-DISCOVERY.json",
              CHAPTERS / "CHAPTER-DISCOVERY.md", REPORTS / "adaptation-log.md"):
        check(p.is_file() and p.stat().st_size > 0, f"产出文件缺失或为空：{p.relative_to(AGENT)}")

    # 占位符/直出扫描（产出文件，不含本报告）
    scan_files = [REG / "BOOK-UNIT-INDEX.md", CHAPTERS / "CHAPTER-DISCOVERY.md"]
    ph = re.compile(r"\bTODO\b|\bFIXME\b|\bTBD\b|待补|<[^>\n]{1,80}>")
    pyv = re.compile(r"\bNone\b|\bTrue\b|\bFalse\b")
    def skip_lines(text: str) -> set[int]:
        """规则锚定节是逐字引用手册原文，本就含『待补/None』等规范字样，不是本系统的占位符。"""
        skip: set[int] = set()
        lines = text.splitlines()
        in_anchor = False
        for i, ln in enumerate(lines, 1):
            if ln.startswith("## 2. 规则锚定"):
                in_anchor = True
                skip.add(i)
                continue
            if in_anchor and ln.startswith("## "):
                in_anchor = False
            if in_anchor:
                skip.add(i)
        return skip

    for p in scan_files:
        text = p.read_text(encoding="utf-8")
        skip = skip_lines(text)
        for m in ph.finditer(text):
            line = text[:m.start()].count("\n") + 1
            if line in skip:
                continue
            check(False, f"占位符 {p.name}:{line} :: {m.group()[:50]}")
        for m in pyv.finditer(text):
            line = text[:m.start()].count("\n") + 1
            if line in skip:
                continue
            check(False, f"Python 值直出 {p.name}:{line} :: {m.group()}")

    # 校验报告（确定性：不含时间戳）
    result = {
        "status": "PASS" if not errors else "FAIL",
        "scope": "第二步真实书适配：机械校验，不含语义正确性判断",
        "refs": stats["refs"],
        "reproduced": stats["reproduced"],
        "errors": len(errors),
        "error_samples": errors[:20],
        "anchors": len(rules["anchors"]),
        "segments": segs["row_count"],
        "objects": objs["object_count"],
        "relations": rels["relation_candidate_count"],
        "figures": figs["figure_count"],
        "refs_per_file": dict(sorted(refs_per_file.items())),
    }
    dump = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    (REPORTS / "validation.json").write_text(dump, encoding="utf-8")
    (REPORTS / "validation.md").write_text(
        "\n".join([
            "# 第二步校验报告",
            "",
            f"结果：**{result['status']}**",
            "",
            f"- SourceRef：{result['refs']} 条，复现 {result['reproduced']} 条",
            f"- 规则锚定：{result['anchors']}；类型 15；受控谓词 {rules['predicates']['controlled_count']}",
            f"- 最细阅读段：{result['segments']}；对象候选 {result['objects']}；关系候选 {result['relations']}；示例图候选 {result['figures']}",
            f"- 错误：{result['errors']}",
            "- 未校验：语义正确性、类型判定、准入判定、关系方向、图注与实物是否相符（均需 Agent/用户裁决）。",
        ]) + "\n", encoding="utf-8"
    )

    if errors:
        print(f"FAIL: refs={stats['refs']} reproduced={stats['reproduced']} errors={len(errors)}")
        for e in errors[:20]:
            print("  -", e)
        return 1
    print(f"PASS: refs={stats['refs']} reproduced={stats['reproduced']} "
          f"anchors={len(rules['anchors'])} errors=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
