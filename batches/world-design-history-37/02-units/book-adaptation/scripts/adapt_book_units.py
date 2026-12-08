#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二步（基于真实《世界设计史》）自动化适配具体的知识元。

边界（来自手册提示词1，运行时逐字锚定）：
  1. 逐段读，列出所有「有名字且有陈述」的对象；每个对象记录名称、行号、来源陈述原文。
  2. 只做发现，不建卡、不判类型、不判角色、不判准入、不判关系方向、不选基线。
  3. 所有值带 path + sha256 + line + 逐字 quote，可回磁盘复现。

用法：python -X utf8 adapt_book_units.py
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
UNITS = ADAPT.parent                    # 02-units
AGENT = UNITS.parent                    # my-agent
KB = AGENT.parent                       # 知识库
ROOT = KB.parent                        # Desktop
CFG = ADAPT / "config" / "unit-probes.json"
REG = ADAPT / "registry"
CHAPTERS = ADAPT / "chapters"
REPORTS = ADAPT / "reports"
STEP1_REG = AGENT / "01-types" / "book-adaptation" / "registry" / "book-type-adaptation.json"


def jval(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Doc:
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
            out["key"], out["value"] = key, value
        return out

    def find_unique(self, needle: str) -> int:
        hits = [i for i, ln in enumerate(self.lines, 1) if needle in ln]
        if len(hits) != 1:
            raise ValueError(f"锚定文本须唯一命中：{needle[:60]!r} -> {len(hits)} 处")
        return hits[0]


# ---------------------------------------------------------------- 规范锚定
def load_rules(cfg: dict) -> tuple[dict, dict, dict]:
    docs = {d["path"]: Doc(d["path"]) for d in cfg["rule_documents"]}
    manual = docs["知识库/知识蒸馏系统搭建手册(1).md"]
    voc_rel = "知识库/COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml"
    voc = docs[voc_rel]

    anchors = {}
    for d in cfg["rule_documents"]:
        if "anchors" not in d:
            continue
        doc = docs[d["path"]]
        for k, needle in d["anchors"].items():
            anchors[k] = doc.ref(doc.find_unique(needle), quote=needle)

    # 15 类从手册 4.1 表逐字解析（复用第一步的 needle 边界）
    type_rows = []
    start = manual.find_unique("| # | 类型 | 回答的问题 | 判定测试 |")
    for i in range(start + 2, len(manual.lines) + 1):
        line = manual.lines[i - 1].strip()
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line[1:-1].split("|")]
        if len(cells) < 4 or not cells[0].isdigit():
            break
        type_rows.append({
            "n": int(cells[0]), "label": cells[1], "question": cells[2], "admission_test": cells[3],
            "source_ref": manual.ref(i),
        })
    if len(type_rows) != 15:
        raise ValueError(f"手册 4.1 应 15 类，实得 {len(type_rows)}")

    # 受控谓词：只读真实 yml 的 types 段
    controlled, legacy, section = [], [], None
    for i, ln in enumerate(voc.lines, 1):
        s = ln.strip()
        if s.startswith("types:"):
            section, _ = "types", voc.ref(i)
            continue
        if s.startswith("legacy_generic_types:"):
            section = "legacy"
            continue
        if s.startswith("inverse:"):
            section = "inverse"
            continue
        m = re.match(r"^-\s+([a-z_][a-z0-9_]*)\s*$", s)
        if m and section in ("types", "legacy"):
            (controlled if section == "types" else legacy).append(m.group(1))
    controlled = sorted(set(controlled))
    legacy = sorted(set(legacy))
    if not controlled:
        raise ValueError("受控谓词表为空，终止不编造")

    return {
        "anchors": anchors,
        "types": type_rows,
        "predicates": {
            "controlled": controlled, "controlled_count": len(controlled),
            "legacy_generic": legacy,
            "source_ref": voc.ref(
                next(i for i, ln in enumerate(voc.lines, 1) if ln.strip() == "types:")
            ),
        },
    }, docs, manual


# ---------------------------------------------------------------- 语料侧
def load_chapters() -> list[dict]:
    step1 = json.loads(STEP1_REG.read_text(encoding="utf-8"))
    chapters = []
    seen = set()
    for r in step1["section_structure"]["rows"]:
        rel = r["chapter_file"]
        if rel in seen:
            continue
        seen.add(rel)
        chapters.append({"rel": rel, "chapter_label": r["chapter_label"], "doc": Doc(rel)})
    # 图注所在章也要纳入（即使该章无 ## 标题）
    for r in step1["figure_observations"]["rows"]:
        rel = r["source_ref"]["path"]
        if rel not in seen:
            seen.add(rel)
            chapters.append({"rel": rel, "chapter_label": r["chapter_label"], "doc": Doc(rel)})
    if not chapters:
        raise ValueError("第一步产物中没有真实章节，终止")
    return chapters


HEAD_RE = re.compile(r"^##\s+(.+)$")


def build_segments(chapters: list[dict], cfg: dict) -> dict:
    """每个 ## 标题（除空）到下一个 ## 标题之间为一个最细阅读段。"""
    rows = []
    for ch in chapters:
        d: Doc = ch["doc"]
        heads = []
        for i, ln in enumerate(d.lines, 1):
            m = HEAD_RE.match(ln.strip())
            if not m:
                continue
            name = m.group(1).strip()
            if name in ("", "#"):
                continue
            heads.append((i, name))
        for idx, (start, name) in enumerate(heads):
            end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else len(d.lines)
            rows.append({
                "segment_id": f"seg-{len(rows)+1:04d}",
                "book": "世界设计史",
                "chapter_label": ch["chapter_label"],
                "chapter_file": ch["rel"],
                "section_literal": name,
                "line_start": start,
                "line_end": end,
                "section_source_ref": d.ref(start),
                "discovery": "discovery_candidate_only",
                "semantic_decision": "pending_agent_review",
                "admitted": False,
            })
    return {"row_count": len(rows), "rows": rows}


def lexical_head(name: str) -> str:
    """机械截断：从右向左遇到功能词即停，取右侧名称头。只是候选，仍需 Agent 确认。"""
    # 功能词/常见谓词字：仅用于定位名称左边界，不改写原文任何字符。
    stop = set("的了在是和与及或为以从到对把被将这那其之也都而则即更最约有无可能要已曾又再还只但并且如若后前中上下里内外等种个些们出现过生产制造用做造发引传继承影响控征开采交易供证标入结合早一之从为称为叫做即")

    def core(s: str) -> str:
        for i in range(len(s) - 1, -1, -1):
            if s[i] in stop:
                head = s[i + 1:]
                return head if head else s
        return s

    # 书名号锚点：name 是内部文字，保留整体；括注锚点：截断
    return core(name)


def build_objects(chapters: list[dict], segments: list[dict], cfg: dict, rules: dict) -> dict:
    disc = cfg["discovery"]
    name_re = re.compile(disc["named_object"]["pattern"])
    maxq = disc["max_quote_chars"]
    rows = []
    counts = Counter()

    # 章 → 该章段列表，便于归属
    by_chapter = defaultdict(list)
    for s in segments:
        by_chapter[s["chapter_file"]].append(s)

    for ch in chapters:
        d: Doc = ch["doc"]
        segs = sorted(by_chapter[ch["rel"]], key=lambda x: x["line_start"])
        if not segs:
            continue
        for si, seg in enumerate(segs):
            lo, hi = seg["line_start"], seg["line_end"]
            for ln in range(lo, hi + 1):
                line = d.lines[ln - 1].strip()
                if not line:
                    continue
                for m in name_re.finditer(line):
                    name = next((g for g in m.groups() if g), None)
                    if not name:
                        continue
                    name = name.strip()
                    # 名称本身必须逐字出现在该行（书名号锚点取内部文字）
                    if name not in line and f"《{name}》" not in line:
                        continue
                    # 来源陈述候选：该行原文（不改写）；空则取空标题下一非空行
                    stmt_line = ln
                    stmt = line
                    if len(stmt) <= len(name) + 2:
                        nxt = ln + 1
                        while nxt <= hi and not d.lines[nxt - 1].strip():
                            nxt += 1
                        if nxt <= hi:
                            stmt_line, stmt = nxt, d.lines[nxt - 1].strip()
                    rows.append({
                        "object_id": f"obj-{len(rows)+1:05d}",
                        "segment_id": seg["segment_id"],
                        "chapter_label": ch["chapter_label"],
                        "section_literal": seg["section_literal"],
                        "name_literal": name[:120],
                        "name_head": lexical_head(name)[:120],
                        "name_head_method": "mechanical_lexical_trim（左侧功能词截断；仍是原文子串，需 Agent 确认名称边界）",
                        "name_source_ref": d.ref(ln, quote=name[:maxq]),
                        "statement_source_ref": d.ref(stmt_line, quote=stmt[:maxq]),
                        "type_observation": {
                            "status": "not_typed",
                            "note": "有名字只是发现条件；类型/角色/准入需 Agent 依手册 4.1–4.5 判定。",
                        },
                        "admission": {
                            "assertion_question": rules["anchors"]["admission_question"]["quote"],
                            "script_judgement": "not_judged",
                            "status": "pending_agent_review",
                        },
                        "semantic_decision": "pending_agent_review",
                        "admitted": False,
                        "card_built": False,
                    })
                    counts["objects"] += 1
    return {
        "object_count": len(rows),
        "objects": rows,
        "note": "手册提示词1：只做发现，不建卡、不判类型、不判角色。名称与陈述均为逐字原文，每条可回磁盘复现。",
    }


def build_relations(chapters: list[dict], segments: list[dict], cfg: dict, rules: dict) -> dict:
    cues = cfg["discovery"]["relation_cues"]
    cue_re = re.compile("|".join(re.escape(c) for c in cues))
    maxq = cfg["discovery"]["max_quote_chars"]
    controlled = set(rules["predicates"]["controlled"])
    if "related_to" in controlled or "associated_with" in controlled:
        raise ValueError("受控表含禁用的泛关联谓词，终止")
    rows = []
    by_chapter = defaultdict(list)
    for s in segments:
        by_chapter[s["chapter_file"]].append(s)
    for ch in chapters:
        d = ch["doc"]
        segs = sorted(by_chapter[ch["rel"]], key=lambda x: x["line_start"])
        for seg in segs:
            for ln in range(seg["line_start"], seg["line_end"] + 1):
                line = d.lines[ln - 1].strip()
                if not line or len(line) < 8:
                    continue
                hits = [c for c in cues if c in line]
                if not hits:
                    continue
                rows.append({
                    "relation_id": f"rel-{len(rows)+1:05d}",
                    "segment_id": seg["segment_id"],
                    "chapter_label": ch["chapter_label"],
                    "section_literal": seg["section_literal"],
                    "cue_literals": hits,
                    "statement_source_ref": d.ref(ln, quote=line[:maxq]),
                    "subject": None,
                    "predicate": None,
                    "object": None,
                    "direction": None,
                    "verdict": "pending_agent_review",
                    "edge_built": False,
                    "controlled_predicates": {
                        "count": len(controlled),
                        "source_ref": rules["predicates"]["source_ref"],
                        "note": "谓词须从该受控表逐字取；脚本不映射、不填写。related_to / associated_with 禁用。",
                    },
                })
    return {
        "relation_candidate_count": len(rows),
        "rows": rows,
        "note": "关系线索只是定位；脚本不判 subject/predicate/object/方向，不建边。手册 7.3：正式边须显式判读放行，证据不足保持 pending。",
    }


def build_figures(chapters: list[dict], segments: list[dict], cfg: dict) -> dict:
    step1 = json.loads(STEP1_REG.read_text(encoding="utf-8"))
    rows = []
    by_chapter = defaultdict(list)
    for s in segments:
        by_chapter[s["chapter_file"]].append(s)
    IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    CAP = re.compile(r"^图\s*[\d]+(?:\.[\d]+)?[：:]")
    for r0 in step1["figure_observations"]["rows"]:
        rel = r0["source_ref"]["path"]
        ln = r0["source_ref"]["line"]
        d = next((c["doc"] for c in chapters if c["rel"] == rel), None)
        if d is None:
            continue
        seg = None
        for s in by_chapter[rel]:
            if s["line_start"] <= ln <= s["line_end"]:
                seg = s
                break
        line = d.lines[ln - 1].strip()
        prev = d.lines[ln - 2].strip() if ln >= 2 else ""
        im = IMG.search(prev)
        rows.append({
            "figure_id": f"fig-{len(rows)+1:05d}",
            "segment_id": seg["segment_id"] if seg else None,
            "section_literal": seg["section_literal"] if seg else None,
            "chapter_label": r0["chapter_label"],
            "caption_source_ref": d.ref(ln, quote=line[:cfg["discovery"]["max_quote_chars"]]),
            "image_reference": im.group(1) if im else None,
            "image_file_exists": bool(r0["image_file_exists"]),
            "figure_card_built": False,
            "note": "示例图只做资产与归属观测；不造图、不造路径、不建图卡、不建图谱。",
        })
    return {"figure_count": len(rows), "rows": rows}


def build_coverage(segments: list[dict], objects: dict, relations: dict, figures: dict) -> dict:
    obj_by = Counter(r["segment_id"] for r in objects["objects"])
    rel_by = Counter(r["segment_id"] for r in relations["rows"])
    fig_by = Counter(r["segment_id"] for r in figures["rows"] if r["segment_id"])
    rows = []
    for s in segments["rows"]:
        sid = s["segment_id"]
        rows.append({
            "segment_id": sid,
            "chapter_label": s["chapter_label"],
            "section_literal": s["section_literal"],
            "section_source_ref": s["section_source_ref"],
            "knowledge_units": obj_by[sid],
            "knowledge_relations": rel_by[sid],
            "example_figures": fig_by[sid],
            "extraction_status": "discovery_candidates_registered",
            "semantic_decision": "pending_agent_review",
        })
    return {"row_count": len(rows), "rows": rows}


def coverage_md(cov: dict, stats: dict) -> str:
    lines = [
        "# 第二步 · 《世界设计史》逐章逐小节发现台账",
        "",
        f"> 生成：{stats['generated_at']}　·　状态 **DISCOVERY_ONLY_NO_CARDS**　·　全局基线 `active_system_id = null`（本步不替用户选）",
        "",
        "每小节一行。三类计数是**原文候选数**，不是已建卡/已建边/已建图卡数；全部 `pending_agent_review`。",
        "",
        "| 段号 | 章 | 小节 | 知识元候选 | 关系候选 | 示例图候选 | 行号 |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for r in cov["rows"]:
        src = r["section_source_ref"]
        lines.append(
            f"| {r['segment_id']} | {r['chapter_label']} | {r['section_literal'][:40]} | "
            f"{r['knowledge_units']} | {r['knowledge_relations']} | {r['example_figures']} | "
            f"{src['path'].split('/')[-1]}:{src['line']} |"
        )
    lines += [
        "",
        "## 诚实边界",
        "",
        "- 只做发现：不建卡、不判类型、不判角色、不判准入、不判关系方向、不选基线。",
        "- 每个候选都带真实 path + sha256 + line + 逐字 quote；`validate_book_units.py` 逐条回磁盘复现。",
        "- 用户硬约束 U1–U5（逐章精读、每小节都读、三类提取、不抽样、全书同粒度）由本台账承载；语义提取留待 Agent。",
    ]
    return "\n".join(lines) + "\n"


def index_md(data: dict) -> str:
    o = data["objects"]
    r = data["relations"]
    f = data["figures"]
    lines = [
        "# 第二步 · 《世界设计史》具体知识元适配索引",
        "",
        f"> 生成：{data['stats']['generated_at']}　·　状态 **DISCOVERY_ONLY_NO_CARDS**",
        "",
        "## 1. 真实来源",
        "",
        f"- 最细阅读段：{data['segments']['row_count']}（来自真实 `## ` 标题）",
        f"- 对象候选：{o['object_count']}；关系候选：{r['relation_candidate_count']}；示例图候选：{f['figure_count']}",
        "- 受控谓词：运行时从真实 `relation-types.yml` 的 `types` 段读取；脚本不填谓词。",
        "",
        "## 2. 规则锚定（运行时逐字）",
        "",
        "| 锚点 | 行号 | 原文 |",
        "|---|---:|---|",
    ]
    for k, v in data["rules"]["anchors"].items():
        lines.append(f"| {k} | {v['line']} | {v['quote'][:90]} |")
    lines += [
        "",
        "## 3. 示例对象候选（前 30 条）",
        "",
        "| 名称头（机械截断，需确认） | 逐字原文锚点 | 章 | 小节 | 行号 | 来源陈述原文（前 60 字） | 状态 |",
        "|---|---|---|---|---|---:|---|",
    ]
    for x in o["objects"][:30]:
        sr = x["statement_source_ref"]
        lines.append(
            f"| {x.get('name_head','')[:30]} | {x['name_literal'][:30]} | {x['chapter_label']} | "
            f"{x['section_literal'][:20]} | {sr['line']} | {sr['quote'][:60]} | pending_agent_review |"
        )
    lines += [
        "",
        "## 4. 诚实边界",
        "",
        "- 手册提示词1：只做发现，不建卡、不判类型、不判角色。",
        "- 不写 `02-units/units/`；不建正式关系边；不建图卡/图谱。",
        "- 未知值严格采用手册 5.6 规定的三选一表达（未核 / 未载 / 不适用），不使用任何占位写法。",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    rules, docs, manual = load_rules(cfg)
    chapters = load_chapters()
    segments = build_segments(chapters, cfg)
    objects = build_objects(chapters, segments["rows"], cfg, rules)
    relations = build_relations(chapters, segments["rows"], cfg, rules)
    figures = build_figures(chapters, segments["rows"], cfg)
    coverage = build_coverage(segments, objects, relations, figures)

    # 源文件哈希登记（运行时）
    src_manifest = {
        "generated_at": stamp(),
        "book_root": "世界设计史",
        "path_base": "C:/Users/TJW/Desktop",
        "chapter_text_count": len(chapters),
        "rule_documents": [
            {
                "path": d["path"], "role": d.get("role"),
                "sha256": docs[d["path"]].sha,
                "lines": len(docs[d["path"]].lines),
            }
            for d in cfg["rule_documents"]
        ],
        "note": "只读取真实存在的章节文本；PDF 仅由第一步登记，不从 PDF 重新 OCR。",
    }

    stats = {
        "generated_at": stamp(),
        "stage": "step-2-book-adaptation-discovery-only",
        "status": "DISCOVERY_ONLY_NO_CARDS",
        "active_system_id": None,
        "segments": segments["row_count"],
        "objects": objects["object_count"],
        "relations": relations["relation_candidate_count"],
        "figures": figures["figure_count"],
        "controlled_predicates": rules["predicates"]["controlled_count"],
        "cards_built": 0, "edges_built": 0, "figure_cards_built": 0,
        "semantic_decisions_made": 0,
    }

    out = {
        "schema": "my-agent.book-unit-adaptation/1.0",
        "rules": rules,
        "source_manifest": src_manifest,
        "segments": segments,
        "objects": objects,
        "relations": relations,
        "figures": figures,
        "coverage": coverage,
        "stats": stats,
        "no_fabrication": cfg["hard_rules"],
    }

    dump(REG / "book-unit-adaptation.json", out)
    dump(REG / "source-manifest.json", src_manifest)
    dump(CHAPTERS / "CHAPTER-DISCOVERY.json", coverage)
    (CHAPTERS / "CHAPTER-DISCOVERY.md").write_text(coverage_md(coverage, stats), encoding="utf-8")
    (REG / "BOOK-UNIT-INDEX.md").write_text(index_md(out), encoding="utf-8")
    (REPORTS / "adaptation-log.md").write_text(
        "\n".join([
            "# 第二步适配运行日志", "",
            f"- 运行时间：{stats['generated_at']}",
            f"- 真实章节：{len(chapters)}；最细阅读段：{segments['row_count']}",
            f"- 对象候选 {objects['object_count']} / 关系候选 {relations['relation_candidate_count']} / 示例图候选 {figures['figure_count']}",
            "- 建卡 0 / 建边 0 / 建图卡 0 / 语义裁决 0",
            "- 全局基线 active_system_id = null，脚本不替用户选。",
        ]) + "\n", encoding="utf-8"
    )

    print(f"[PASS] 段 {segments['row_count']} | 对象候选 {objects['object_count']} | "
          f"关系候选 {relations['relation_candidate_count']} | 示例图候选 {figures['figure_count']} | "
          f"建卡 0 | 语义裁决 0")
    print(f"  规则锚点 {len(rules['anchors'])} | 类型 15 | 受控谓词 {rules['predicates']['controlled_count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
