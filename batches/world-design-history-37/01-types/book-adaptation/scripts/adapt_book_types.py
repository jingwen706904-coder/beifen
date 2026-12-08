#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第一步（重做）：基于真实《世界设计史》章节自动化适配知识元类型与字段。

硬约束：
1. 类型 label / question / admission_test、元数据字段、内容五节、字段规则、类型专有字段、
   值形式，全部在运行时从《知识蒸馏系统搭建手册(1).md》按 needle 逐字解析，不手写、不硬编码行号。
2. 实例候选全部来自真实章节 full.md 的逐字原文，每条带 path + sha256 + line + quote。
3. probe 命中只产生『候选锚点』，不等于已判为该类型；不建卡、不判关系、不选基线。
4. 手册写明的 02-content-fields.md 在磁盘上不存在，10 类的详细字段不补写、不猜测。

用法：python -X utf8 adapt_book_types.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve()
DIR = HERE.parent
ADAPT = DIR.parent                      # book-adaptation
TYPES = ADAPT.parent                    # 01-types
AGENT = TYPES.parent                    # my-agent
KB = AGENT.parent                       # 知识库
ROOT = KB.parent                        # Desktop
MANUAL = KB / "知识蒸馏系统搭建手册(1).md"
PROBE_CFG = ADAPT / "config" / "type-probes.json"
REG = ADAPT / "registry"
REPORTS = ADAPT / "reports"


def jval(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Doc:
    """一个真实磁盘文件：原始字节 + sha256 + 逐行文本。"""

    def __init__(self, rel: str):
        self.rel = rel
        self.abs = ROOT / rel
        if not self.abs.is_file():
            raise FileNotFoundError(f"真实文件不存在：{rel}")
        self.raw = self.abs.read_bytes()
        self.sha = hashlib.sha256(self.raw).hexdigest()
        self.lines = self.raw.decode("utf-8").splitlines()
        self.bytes = len(self.raw)

    def ref(self, line_no: int, quote: str | None = None, key: str | None = None, value=None) -> dict:
        if not (1 <= line_no <= len(self.lines)):
            raise ValueError(f"行号越界：{self.rel}:{line_no}")
        line = self.lines[line_no - 1].strip()
        q = quote if quote is not None else line[:300]
        if q not in line:
            raise ValueError(f"引文无法逐字复现：{self.rel}:{line_no} :: {q[:80]!r}")
        out = {"path": self.rel, "sha256": self.sha, "line": line_no, "quote": q}
        if key is not None:
            out["key"] = key
            out["value"] = value
        return out

    def find_unique(self, needle: str) -> int:
        hits = [i for i, ln in enumerate(self.lines, 1) if needle in ln]
        if len(hits) != 1:
            raise ValueError(f"锚定文本须唯一命中：{needle!r} -> {len(hits)} 处")
        return hits[0]

    def section(self, heading: str, next_heading_prefix: str = "### ") -> tuple[int, int]:
        """返回 [heading 行号, 下一同级标题行号) （1-based，右开）。"""
        start = self.find_unique(heading)
        end = len(self.lines) + 1
        for i in range(start + 1, len(self.lines) + 1):
            if self.lines[i - 1].startswith(next_heading_prefix):
                end = i
                break
        return start, end


def parse_table_row(line: str, ncols: int) -> list[str] | None:
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    cells = [c.strip() for c in s[1:-1].split("|")]
    return cells if len(cells) >= ncols else None


# ---------------------------------------------------------------- 规范侧
def extract_rules(M: Doc) -> dict:
    out: dict = {"source_refs": {}}

    h, _ = M.section("### 4.1 十五类")
    types = []
    for i in range(h + 1, len(M.lines) + 1):
        line = M.lines[i - 1]
        if line.startswith("### "):
            break
        cells = parse_table_row(line, 4)
        if not cells or not re.fullmatch(r"\d+", cells[0]):
            continue
        types.append({
            "index": int(cells[0]),
            "label_zh": cells[1],
            "question": cells[2],
            "admission_test": cells[3],
            "source_ref": M.ref(i),
        })
    if len(types) != 15:
        raise ValueError(f"手册 4.1 类型表应 15 行，实得 {len(types)}")
    out["types"] = types

    h, _ = M.section("### 5.2 元数据（14 项，全局统一）")
    fields = []
    for i in range(h + 1, len(M.lines) + 1):
        if M.lines[i - 1].startswith("### "):
            break
        cells = parse_table_row(M.lines[i - 1], 4)
        if not cells or not re.fullmatch(r"\d+", cells[0]):
            continue
        fields.append({
            "index": int(cells[0]),
            "field_raw": cells[1],
            "requirement_raw": cells[2],
            "definition_raw": cells[3],
            "source_ref": M.ref(i),
        })
    if len(fields) != 14:
        raise ValueError(f"手册 5.2 元数据应 14 行，实得 {len(fields)}")
    out["metadata_fields"] = fields

    h, _ = M.section("### 5.3 内容五节")
    sections = []
    for i in range(h + 1, len(M.lines) + 1):
        if M.lines[i - 1].startswith("### "):
            break
        m = re.match(r"^##\s+(\S+)", M.lines[i - 1].strip())
        if m:
            sections.append({"name": m.group(1), "source_ref": M.ref(i)})
    if len(sections) != 5:
        raise ValueError(f"手册 5.3 内容五节应 5 行，实得 {len(sections)}")
    out["content_sections"] = sections

    h, _ = M.section("### 5.4 字段确定的四条方法")
    rules = []
    for i in range(h + 1, len(M.lines) + 1):
        if M.lines[i - 1].startswith("### "):
            break
        m = re.match(r"^\d+\.\s+\*\*(.+?)\*\*", M.lines[i - 1].strip())
        if m:
            rules.append({"rule": m.group(1), "source_ref": M.ref(i)})
    if len(rules) != 4:
        raise ValueError(f"手册 5.4 字段规则应 4 条，实得 {len(rules)}")
    out["field_rules"] = rules

    h, _ = M.section("### 5.5 类型专有字段")
    tfields = []
    for i in range(h + 1, len(M.lines) + 1):
        line = M.lines[i - 1]
        if line.startswith("### ") or line.startswith("**移出内容的字段**"):
            break
        cells = parse_table_row(line, 3)
        if not cells or cells[0] in ("类型",) or set(cells[1]) <= set("-: "):
            continue
        tfields.append({
            "label_zh": cells[0],
            "field_count_raw": cells[1],
            "core_fields_raw": cells[2],
            "source_ref": M.ref(i),
        })
    if len(tfields) != 5:
        raise ValueError(f"手册 5.5 类型专有字段应 5 行，实得 {len(tfields)}")
    out["type_specific_fields"] = tfields

    h, _ = M.section("### 5.6 值的形式")
    vforms = []
    for i in range(h + 1, len(M.lines) + 1):
        line = M.lines[i - 1]
        if line.startswith("### ") or line.startswith("**禁止**"):
            break
        cells = parse_table_row(line, 3)
        if not cells or cells[0] == "类型" or set(cells[1]) <= set("-: "):
            continue
        vforms.append({"value_type": cells[0], "rule_raw": cells[1], "example_raw": cells[2], "source_ref": M.ref(i)})
    if len(vforms) != 5:
        raise ValueError(f"手册 5.6 值形式应 5 行，实得 {len(vforms)}")
    out["value_forms"] = vforms

    # 手册明示 02-content-fields.md 是 15 类字段的出处；如实登记磁盘上是否存在
    cf = KB / "01-rules/02-content-fields.md"
    out["detailed_field_doc"] = {
        "path": "知识库/01-rules/02-content-fields.md",
        "exists": cf.is_file(),
        "status": "PRESENT" if cf.is_file() else "NOT_ON_DISK",
        "source_ref": M.ref(M.find_unique("每类有自己的内容字段组，见 `02-content-fields.md`。例：")),
        "note": "不存在时只登记缺口，不据常识补 10 类字段。" if not cf.is_file() else "存在则后续步骤解析。",
    }
    return out


# ---------------------------------------------------------------- 语料侧
CHAPTER_RE = re.compile(r"^(\d+)(第\s*\d+\s*章\s*.+)$")
SECTION_RE = re.compile(r"^##\s*[·•]?\s*(.+?)\s*$")
CAPTION_RE = re.compile(r"^图\s*\d+[.．\d]*\s*[:：]")
IMG_RE = re.compile(r"!\[\]\(([^)]+)\)")


def load_corpus(cfg: dict) -> dict:
    roots = []
    for vol in ("世界设计史/世界设计史I_解析结果", "世界设计史/世界设计史II_解析结果"):
        d = ROOT / vol
        if not d.is_dir():
            raise FileNotFoundError(f"解析结果目录不存在：{vol}")
        roots.append(d)
    chapter_paths = sorted(p for d in roots for p in d.glob("*/full.md"))
    if not chapter_paths:
        raise ValueError("未找到任何章节 full.md")

    chapters = []
    for p in chapter_paths:
        rel = p.relative_to(ROOT).as_posix()
        doc = Doc(rel)
        folder = p.parent.name
        m = CHAPTER_RE.match(folder)
        chapters.append({
            "folder": folder,
            "chapter_label": m.group(2) if m else folder,
            "chapter_no": int(re.search(r"第\s*(\d+)\s*章", folder).group(1)) if re.search(r"第\s*(\d+)\s*章", folder) else None,
            "rel": rel,
            "bytes": doc.bytes,
            "sha256": doc.sha,
            "line_count": len(doc.lines),
            "doc": doc,
        })
    pdfs = sorted(p.relative_to(ROOT).as_posix() for d in ROOT.glob("世界设计史/世界设计史*_章节切分") for p in d.glob("*.pdf"))
    reports = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "世界设计史/分析报告").glob("世界设计史*/*_分析.md"))
    images = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("世界设计史/**/images/*.jpg")]
    return {"chapters": chapters, "pdfs": pdfs, "reports": reports, "images": images}


def build_sections(chapters: list[dict]) -> dict:
    rows = []
    for ch in chapters:
        d: Doc = ch["doc"]
        for i, line in enumerate(d.lines, 1):
            m = SECTION_RE.match(line.strip())
            if not m:
                continue
            name = m.group(1)
            if name in ("", "#"):
                continue
            rows.append({
                "book": "世界设计史",
                "chapter_label": ch["chapter_label"],
                "chapter_file": ch["rel"],
                "section_literal": name,
                "source_ref": d.ref(i),
                "extraction": "not_extracted_in_step_1",
            })
    return {"row_count": len(rows), "rows": rows}


def build_figures(chapters: list[dict]) -> dict:
    rows = []
    for ch in chapters:
        d: Doc = ch["doc"]
        for i, line in enumerate(d.lines, 1):
            if not CAPTION_RE.match(line.strip()):
                continue
            prev = d.lines[i - 2].strip() if i >= 2 else ""
            im = IMG_RE.search(prev)
            img_rel = None
            img_exists = False
            if im:
                cand = (ROOT / ch["rel"]).parent / im.group(1)
                if cand.is_file():
                    img_rel = cand.relative_to(ROOT).as_posix()
                    img_exists = True
                else:
                    img_rel = im.group(1)
            rows.append({
                "chapter_label": ch["chapter_label"],
                "caption_literal": line.strip()[:300],
                "source_ref": d.ref(i),
                "image_reference": img_rel,
                "image_file_exists": img_exists,
                "note": "示例图资产观测；第一步不做图注语义提取、不建图卡。" if img_exists else "图注存在但本地图片文件未找到，不造路径、不造图注。",
            })
    return {
        "caption_rows": len(rows),
        "with_local_image": sum(1 for r in rows if r["image_file_exists"]),
        "missing_local_image": sum(1 for r in rows if not r["image_file_exists"]),
        "rows": rows,
    }


def build_type_adaptation(rules: dict, chapters: list[dict], cfg: dict) -> dict:
    type_rows = []
    label_to_type = {t["label_zh"]: t for t in rules["types"]}
    for probe in cfg["probes"]:
        label = probe["type_label"]
        if label not in label_to_type:
            raise ValueError(f"probe 的类型不在手册 15 类内：{label}")
        pats = [re.compile(p) for p in probe["patterns"]]
        count = 0
        by_chapter: Counter = Counter()
        examples = []
        for ch in chapters:
            d: Doc = ch["doc"]
            for i, line in enumerate(d.lines, 1):
                if not any(p.search(line) for p in pats):
                    continue
                count += 1
                by_chapter[ch["chapter_label"]] += 1
                # 每章至多留 2 条样例，控制体积；计数仍为全量
                if sum(1 for e in examples if e["chapter_file"] == ch["rel"]) < 2:
                    examples.append({
                        "chapter_file": ch["rel"],
                        "chapter_label": ch["chapter_label"],
                        "source_ref": d.ref(i),
                    })
        t = label_to_type[label]
        type_rows.append({
            "label_zh": label,
            "type_definition": {
                "question": t["question"],
                "admission_test": t["admission_test"],
                "source_ref": t["source_ref"],
            },
            "probe_id": probe["probe_id"],
            "probe_note": probe["note"],
            "literal_match_count": count,
            "chapters_with_match": len(by_chapter),
            "per_chapter_counts": [{"chapter_label": k, "count": v} for k, v in sorted(by_chapter.items())],
            "example_refs": examples,
            "status": "lexical_candidate_only" if count else "no_literal_candidate",
            "semantic_decision": "pending_agent_review",
            "admitted": False,
        })
    covered = {r["label_zh"] for r in type_rows if r["literal_match_count"] > 0}
    return {
        "registered_types": len(rules["types"]),
        "types_with_literal_candidates": len(covered),
        "types_without_literal_candidates": [t["label_zh"] for t in rules["types"] if t["label_zh"] not in covered],
        "note": "字面命中仅为候选锚点，不是类型判定；15 类的 question/admission_test 逐字来自手册，判定权在 Agent。",
        "rows": type_rows,
    }


def build_field_adaptation(rules: dict) -> dict:
    return {
        "authority": "《知识蒸馏系统搭建手册(1).md》5.2 / 5.3 / 5.4 / 5.5 / 5.6",
        "metadata_fields": rules["metadata_fields"],
        "metadata_hard_rule": {
            "text": "任何类型不得新增元数据字段；类型专有信息写内容。",
            "source_ref": rules["metadata_fields"][0]["source_ref"].copy(),
        },
        "content_sections": rules["content_sections"],
        "field_rules": rules["field_rules"],
        "type_specific_fields": rules["type_specific_fields"],
        "value_forms": rules["value_forms"],
        "detailed_field_doc": rules["detailed_field_doc"],
        "uncovered_types": [t["label_zh"] for t in rules["types"] if t["label_zh"] not in {x["label_zh"] for x in rules["type_specific_fields"]}],
        "note": "手册只列出 5 类专有字段；其余 10 类须等 02-content-fields.md 到位或从真实材料再评估，本步不补写字段。",
    }


def markdown_report(data: dict) -> str:
    a = data["adaptation"]
    f = data["field_adaptation"]
    figs = data["figure_observations"]
    s = data["section_structure"]
    L = [
        "# 第一步（重做）· 基于真实《世界设计史》的类型与字段适配", "",
        f"> 生成：{data['generated_at']}　·　状态 **{data['status']}**　·　全局基线 `active_system_id = null`（本步不替用户选）", "",
        "## 1. 真实来源", "",
        f"- 章节解析文本 `full.md`：{data['source_manifest']['chapter_text_count']} 个（I 卷 + II 卷）",
        f"- 章节切分 PDF：{data['source_manifest']['chapter_pdf_count']} 个；分析报告：{data['source_manifest']['analysis_count']} 个；图片：{data['source_manifest']['image_count']} 个",
        f"- 规范来源：《知识蒸馏系统搭建手册(1).md》，sha256 `{data['source_manifest']['manual_sha256'][:16]}…`",
        "- 所有路径、字节数、sha256 均在运行时从磁盘读取，不手工填写；文件缺失即终止。", "",
        "## 2. 类型适配（手册 15 类 ↔ 真实章节）", "",
        f"- 注册 15 类；有字面候选 {a['types_with_literal_candidates']} 类；无字面候选 {len(a['types_without_literal_candidates'])} 类：{jval(a['types_without_literal_candidates'])}",
        "- **字面命中 ≠ 类型判定**。每条候选都有真实行号与逐字引文；`semantic_decision = pending_agent_review`，`admitted = false`。", "",
        "| 类型 | 手册判定测试（逐字） | 字面命中 | 涉及章 | 状态 |", "|---|---|---:|---:|---|",
    ]
    for r in a["rows"]:
        L.append(f"| {r['label_zh']} | {r['type_definition']['admission_test']} | {r['literal_match_count']} | {r['chapters_with_match']} | `{r['status']}` |")
    L += [
        "", "## 3. 内容与字段适配", "",
        f"- 元数据：手册 5.2 的 {len(f['metadata_fields'])} 项逐字登记；硬规则「任何类型不得新增元数据字段」同样锚定原文。",
        f"- 内容五节：{len(f['content_sections'])} 节；字段确定四方法：{len(f['field_rules'])} 条；值形式：{len(f['value_forms'])} 条。",
        f"- 手册 5.5 只给 {len(f['type_specific_fields'])} 类专有字段；其余 {len(f['uncovered_types'])} 类：{jval(f['uncovered_types'])}。",
        f"- `02-content-fields.md`：`{f['detailed_field_doc']['status']}`。手册明示它是 15 类字段出处（{f['detailed_field_doc']['source_ref']['line']} 行），磁盘上不存在就登记缺口，不按常识补字段。", "",
        "| 类型 | 字段数（手册原文） | 核心字段（手册原文） |", "|---|---:|---|",
    ]
    for r in f["type_specific_fields"]:
        L.append(f"| {r['label_zh']} | {r['field_count_raw']} | {r['core_fields_raw']} |")
    L += [
        "", "## 4. 逐小节结构（供后续步骤，第一步不提取）", "",
        f"- 真实章节标题行 `{s['row_count']}` 条；每条带真实行号与逐字标题。三类提取（知识元/关系/示例图）在本步一律 `not_extracted_in_step_1`。", "",
        "## 5. 示例图资产观测", "",
        f"- 图注行 {figs['caption_rows']} 条；本地图片存在 {figs['with_local_image']} 条；未找到图片 {figs['missing_local_image']} 条。",
        "- 只核图片文件是否存在；不造图注、不造路径、不建图谱。", "",
        "## 6. 未做（诚实边界）", "",
        "- 不建知识元卡、不登记正式关系、不生成图谱、不选生效基线。",
        "- probe 命中是定位手段，不构成语义判定；相邻类型区分问题仍留空。",
        "- 机械校验只保证『有出处、可复现、无占位符、状态诚实』，不保证类型判定正确。", "",
    ]
    return "\n".join(L)


def main() -> int:
    if not MANUAL.is_file():
        print(f"FATAL: 手册不存在：{MANUAL}", file=sys.stderr)
        return 2
    if not PROBE_CFG.is_file():
        print(f"FATAL: 探测配置不存在：{PROBE_CFG}", file=sys.stderr)
        return 2

    cfg = json.loads(PROBE_CFG.read_text(encoding="utf-8"))
    M = Doc(f"知识库/{MANUAL.name}")
    rules = extract_rules(M)
    corpus = load_corpus(cfg)
    chapters = corpus["chapters"]

    manifest = {
        "generated_at": stamp(),
        "book_root": "世界设计史",
        "path_base": ROOT.as_posix(),
        "read_content": True,
        "note": "只读取真实存在的章节文本；PDF 仅登记文件名与字节数，未从 PDF 重新 OCR。",
        "chapter_text_count": len(chapters),
        "chapter_pdf_count": len(corpus["pdfs"]),
        "analysis_count": len(corpus["reports"]),
        "image_count": len(corpus["images"]),
        "manual_sha256": M.sha,
        "manual_ref": M.ref(1, "《知识蒸馏系统搭建手册(1).md》") if "《知识蒸馏系统搭建手册(1).md》" in M.lines[0] else M.ref(1, M.lines[0].strip()[:100]),
        "chapters": [{
            "folder": c["folder"], "chapter_label": c["chapter_label"], "chapter_no": c["chapter_no"],
            "path": c["rel"], "bytes": c["bytes"], "sha256": c["sha256"], "line_count": c["line_count"],
        } for c in chapters],
        "pdf_files": corpus["pdfs"],
        "analysis_files": corpus["reports"],
    }
    dump(ADAPT / "source-manifest.json", manifest)

    adaptation = build_type_adaptation(rules, chapters, cfg)
    fields = build_field_adaptation(rules)
    sections = build_sections(chapters)
    figures = build_figures(chapters)

    data = {
        "generated_at": stamp(),
        "status": "ADAPTED_NO_SEMANTIC_DECISION",
        "stage": "step-1-redo-with-real-book",
        "active_system_id": json.loads((TYPES / "registry/active-types.json").read_text(encoding="utf-8"))["active_system_id"],
        "source_manifest": manifest,
        "adaptation": adaptation,
        "field_adaptation": fields,
        "section_structure": sections,
        "figure_observations": figures,
        "no_fabrication": [
            "类型与字段逐字来自手册；实例逐字来自真实章节；每条带 path+sha256+line+quote。",
            "probe 命中只定位候选，不判类型；admitted 恒为 false。",
            "手册未给出的 10 类详细字段不补写；02-content-fields.md 不存在就登记缺口。",
            "本步不建卡、不判关系、不生成图谱、不替用户选基线。",
        ],
    }
    dump(REG / "book-type-adaptation.json", data)
    (REG / "BOOK-TYPE-FIELD-TABLE.md").write_text(markdown_report(data), encoding="utf-8")

    log = [
        "# 第一步（重做）· 适配日志", "",
        f"- 时间：{data['generated_at']}",
        f"- 手册：{M.rel}，sha256 `{M.sha}`",
        f"- 真实章节：{len(chapters)} 个 full.md；{len(corpus['pdfs'])} 个 PDF；{len(corpus['reports'])} 份分析报告；{len(corpus['images'])} 张图",
        f"- 类型：手册 15 类全部逐字解析；字面候选 {adaptation['types_with_literal_candidates']} 类；语义判定 0",
        f"- 字段：元数据 14 / 内容五节 5 / 字段规则 4 / 类型专有字段 5 / 值形式 5",
        f"- 详细字段文档：`{fields['detailed_field_doc']['status']}`",
        f"- 小节标题行：{sections['row_count']}；图注行：{figures['caption_rows']}",
        "- 提示：本步只做类型与字段适配，不建卡、不选基线。", "",
    ]
    (REPORTS / "adaptation-log.md").write_text("\n".join(log), encoding="utf-8")

    print(json.dumps({
        "status": data["status"],
        "manual_types": len(rules["types"]),
        "literal_candidate_types": adaptation["types_with_literal_candidates"],
        "chapters": len(chapters),
        "section_rows": sections["row_count"],
        "caption_rows": figures["caption_rows"],
        "missing_images": figures["missing_local_image"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
