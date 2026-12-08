#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第一步（重做）机械校验器：逐条回磁盘复现 SourceRef、重算真实计数、查状态诚实与占位符。"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve()
ADAPT = HERE.parent.parent
TYPES = ADAPT.parent
AGENT = TYPES.parent
KB = AGENT.parent
ROOT = KB.parent
DATA = ADAPT / "registry" / "book-type-adaptation.json"
REPORTS = ADAPT / "reports"

errors: list[str] = []
stats: Counter = Counter()


def check(ok: bool, msg: str) -> None:
    if not ok:
        errors.append(msg)


def jval(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def verify_ref(ref: dict, where: str) -> None:
    stats["refs"] += 1
    rel = ref.get("path")
    if not isinstance(rel, str):
        check(False, f"{where}: path 非字符串")
        return
    p = ROOT / rel
    if not p.is_file():
        check(False, f"{where}: 文件不存在 {rel}")
        return
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ref.get("sha256"):
        check(False, f"{where}: sha256 漂移 {rel}")
        return
    ln = ref.get("line")
    if not isinstance(ln, int):
        check(False, f"{where}: line 非整数")
        return
    lines = raw.decode("utf-8").splitlines()
    if not (1 <= ln <= len(lines)):
        check(False, f"{where}: 行号越界 {rel}:{ln}")
        return
    line = lines[ln - 1].strip()
    quote = ref.get("quote")
    if not isinstance(quote, str) or quote not in line:
        check(False, f"{where}: 引文不可复现 {rel}:{ln}")
        return
    if "key" in ref:
        value = ref.get("value")
        j = jval(value)
        ok = ((value is None and "null" in line) or j in line or str(value) in line)
        check(ok, f"{where}: key/value 不符 {rel}:{ln}")
    stats["refs_ok"] += 1


def walk_refs(node, where="$"):
    if isinstance(node, dict):
        if {"path", "sha256", "line", "quote"} <= set(node):
            verify_ref(node, where)
        for k, v in node.items():
            walk_refs(v, f"{where}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_refs(v, f"{where}[{i}]")


def main() -> int:
    if not DATA.is_file():
        print(f"FATAL: 缺产出 {DATA}", file=sys.stderr)
        return 2
    d = json.loads(DATA.read_text(encoding="utf-8"))

    # 1. 全部 SourceRef 复现
    walk_refs(d)

    # 2. 重算真实计数
    chapters = sorted(p for v in ("世界设计史/世界设计史I_解析结果", "世界设计史/世界设计史II_解析结果")
                      for p in (ROOT / v).glob("*/full.md"))
    pdfs = sorted(p for v in ROOT.glob("世界设计史/世界设计史*_章节切分") for p in v.glob("*.pdf"))
    reports = sorted((ROOT / "世界设计史/分析报告").glob("世界设计史*/*_分析.md"))
    images = list(ROOT.glob("世界设计史/**/images/*.jpg"))
    m = d["source_manifest"]
    check(m["chapter_text_count"] == len(chapters), f"章节 full.md 计数不符：{m['chapter_text_count']} vs {len(chapters)}")
    check(m["chapter_pdf_count"] == len(pdfs), "PDF 计数不符")
    check(m["analysis_count"] == len(reports), "分析报告计数不符")
    check(m["image_count"] == len(images), "图片计数不符")
    stats["chapters"] = len(chapters)
    stats["reports"] = len(reports)
    stats["images"] = len(images)

    # 3. 每章 sha256 / 行号重算
    for c in m["chapters"]:
        p = ROOT / c["path"]
        check(p.is_file(), f"来源章节不存在：{c['path']}")
        if not p.is_file():
            continue
        raw = p.read_bytes()
        check(hashlib.sha256(raw).hexdigest() == c["sha256"], f"章节 sha256 漂移：{c['path']}")
        check(len(raw.decode("utf-8").splitlines()) == c["line_count"], f"章节行数漂移：{c['path']}")

    # 4. 手册 15 类、字段数、类型专有字段重解析
    manual = ROOT / m["manual_ref"]["path"]
    check(manual.is_file(), "手册不存在")
    if manual.is_file():
        mlines = manual.read_text(encoding="utf-8").splitlines()
        types = d["adaptation"]["rows"]
        check(len(types) == 15, "适配类型数不为 15")
        for r in types:
            ref = r["type_definition"]["source_ref"]
            line = mlines[ref["line"] - 1]
            check(r["label_zh"] in line, f"类型不在手册原文该行：{r['label_zh']}")
            check(r["type_definition"]["question"] in line, f"类型 question 不在手册原文：{r['label_zh']}")
            check(r["type_definition"]["admission_test"] in line, f"判定测试不在手册原文：{r['label_zh']}")
        f = d["field_adaptation"]
        check(len(f["metadata_fields"]) == 14, "元数据字段数不为 14")
        check(len(f["content_sections"]) == 5, "内容五节数不为 5")
        check(len(f["field_rules"]) == 4, "字段规则数不为 4")
        check(len(f["type_specific_fields"]) == 5, "类型专有字段数不为 5")
        check(len(f["value_forms"]) == 5, "值形式数不为 5")
        check(len(f["uncovered_types"]) == 10, f"未覆盖类型数不为 10：{f['uncovered_types']}")
        detailed = ROOT / f["detailed_field_doc"]["path"]
        check(detailed.is_file() == f["detailed_field_doc"]["exists"], "02-content-fields.md 存在性登记不符")

    # 5. 状态诚实
    check(d["active_system_id"] is None, "本步替用户选了基线")
    check(d["status"] == "ADAPTED_NO_SEMANTIC_DECISION", "状态不符")
    for r in d["adaptation"]["rows"]:
        check(r["admitted"] is False, f"字面候选被写成 admitted：{r['label_zh']}")
        check(r["semantic_decision"] == "pending_agent_review", f"语义判定未挂起：{r['label_zh']}")
    for s in d["section_structure"]["rows"]:
        check(s["extraction"] == "not_extracted_in_step_1", "小节提取列被预填")
    check(d["section_structure"]["row_count"] == len(d["section_structure"]["rows"]), "小节行数不符")

    # 6. 图注图片存在性复核
    figs = d["figure_observations"]
    checked = 0
    for r in figs["rows"]:
        ref = r["source_ref"]
        p = ROOT / ref["path"]
        if not p.is_file():
            check(False, f"图注来源文件不存在：{ref['path']}")
            continue
        line = p.read_text(encoding="utf-8").splitlines()[ref["line"] - 1].strip()
        check(r["caption_literal"] in line, "图注逐字复现失败")
        if r["image_reference"] and r["image_file_exists"]:
            check((ROOT / r["image_reference"]).is_file(), f"图片文件不存在：{r['image_reference']}")
        checked += 1
    stats["captions"] = checked
    check(figs["caption_rows"] == len(figs["rows"]), "图注行数不符")

    # 7. 占位符与 Python 值直出扫描（排除本报告自身）
    banned = re.compile(r"\b(None|True|False)\b|TODO|FIXME|<[^>\n]{1,40}>|待补")
    scan = [ADAPT / "registry/BOOK-TYPE-FIELD-TABLE.md", ADAPT / "source-manifest.json",
            ADAPT / "config/type-probes.json", ADAPT / "reports/adaptation-log.md"]
    for p in scan:
        if not p.is_file():
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if banned.search(line):
                check(False, f"占位符/Python 值直出：{p.name}:{i} :: {line[:120]}")

    # validation.json 被下游第三步以 sha256 锚定，不能含易变时间戳；运行时间只写人读的 md。
    run_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = {
        "status": "PASS" if not errors else "FAIL",
        "scope": "第一步（重做）机械校验；不含语义正确性判断",
        "stats": dict(stats),
        "error_count": len(errors),
        "errors": errors[:50],
        "not_checked": [
            "probe 命中的对象是否真属于该类型",
            "手册字段是否覆盖该类全部属性",
            "小节标题是否应进一步拆分",
            "图注与图片内容是否对应",
        ],
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 第一步（重做）· 校验报告", "",
        f"- 结论：**{result['status']}**",
        f"- 时间：{run_at}",
        f"- SourceRef：{stats['refs_ok']}/{stats['refs']} 条回磁盘逐字复现",
        f"- 真实章节：{stats['chapters']}；分析报告：{stats['reports']}；图片：{stats['images']}；图注：{stats['captions']}",
        f"- 错误：{len(errors)}", "",
        "## 未校验（语义边界）", "",
    ]
    md += [f"- {x}" for x in result["not_checked"]]
    md += [""]
    (REPORTS / "validation.md").write_text("\n".join(md), encoding="utf-8")

    print(json.dumps({k: result[k] for k in ("status", "error_count")} | {"stats": result["stats"]}, ensure_ascii=False, indent=2))
    if errors:
        for e in errors[:20]:
            print("ERROR:", e, file=sys.stderr)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
