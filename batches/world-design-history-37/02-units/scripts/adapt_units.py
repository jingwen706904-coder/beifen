#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent 第二步：具体知识元自动化适配引擎（机械层）。

分工（知识蒸馏系统搭建手册 L202）：脚本不判类型、不判准入、不判关系方向。
本脚本只做：来源登记 -> 切分 -> 逐行溯源 -> 四层登记 -> 字段/类型/谓词对齐观察
-> 分类账与缺口池。所有语义裁决留给 Agent 与用户。

用法：
  python -X utf8 adapt_units.py                       # 默认 selftest：真实语料回读
  python -X utf8 adapt_units.py --mode ingest        # 正式建卡（需基线 + 已登记章节）
  python -X utf8 adapt_units.py --mode ingest --system kds-15 --source <相对知识库的文件.md>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP2 = HERE.parent
AGENT = STEP2.parent
KB = AGENT.parent
REG_DIR = AGENT / "01-types" / "registry"
CORPUS = STEP2 / "corpus"
CORPUS_UNITS = CORPUS / "units"
REPORTS = STEP2 / "reports"
FORMAL_UNITS = STEP2 / "units"

SYSTEM_IDS = ["kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8"]

EVIDENCE_KEYS = {
    "sources", "citation", "location", "sentence_summary", "original_quotes",
    "source_span", "text", "evidence_ref", "doc_id", "source_file",
    "source_file_status", "process_ref", "claim_id", "claim_scope",
    "independence_group", "work_id", "access_date",
}
RELATION_KEYS = {"relations", "weak_associations", "related"}

TOP_KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_\[\].]*)\s*:(.*)$")
NEST_KEY = re.compile(r"^\s+(?:-\s+)?([A-Za-z_][A-Za-z0-9_\[\].]*)\s*:(.*)$")
BOLD_FIELD = re.compile(r"^\s*[-*]?\s*\*\*([A-Za-z_][A-Za-z0-9_\[\].]*)\*\*\s*[::]")
BACKTICK_FIELD = re.compile(r"`([A-Za-z_][A-Za-z0-9_\[\].]*)`")
TYPE_HEADING = re.compile(r"^##\s+.*`([a-z_]+)`\s*$")
EXAMPLE_HEADING = re.compile(r"^###\s+示例(\d+)[：:]\s*(.+)$")
MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
DIRECTION_MARK = re.compile(r"^\s*([←→↔])\s*")
FIG_PAT = re.compile(
    r"(image_assets|图注|图版|插图(?!者)|图\s*[〇一二三四五六七八九十\d]+|Fig\.?\s*\d+|figure\s*\d+)",
    re.IGNORECASE,
)
RELATION_HEADING = re.compile(r"^###\s+.*(关系记录|关系候选)")
FILE_TOKEN_SUFFIX = re.compile(r"\.(csv|md|yml|yaml|json|py|txt|html|pdf|js|sh)$", re.IGNORECASE)
PLACEHOLDER = re.compile(r"<[^>\n]{1,80}>|TODO|待补|FIXME|\bNone\b|\bTBD\b")


# --------------------------------------------------------------------------- 来源

class Doc:
    """只读真实文件，缓存行与 sha256；所有 SourceRef 从这里生成。"""

    def __init__(self, rel: str):
        self.rel = rel
        self.path = KB / rel
        if not self.path.is_file():
            raise FileNotFoundError(f"登记的来源文件不存在，拒绝猜内容：{rel}")
        raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self.size = len(raw)
        self.lines = raw.decode("utf-8").splitlines()
        self.n_lines = len(self.lines)

    def ref(self, line: int) -> dict:
        if not (1 <= line <= self.n_lines):
            raise IndexError(f"{self.rel} 无 L{line}（共 {self.n_lines} 行）")
        return {"path": self.rel, "sha256": self.sha256, "line": line,
                "quote": self.lines[line - 1]}

    def line(self, n: int) -> str:
        return self.lines[n - 1]


def load_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def dump_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------- 第一步产物

def load_registry() -> tuple[dict, dict]:
    """读取四套体系真实登记的字段名与类型 id/中文名。不合并、不裁决。"""
    fields, types = {}, {}
    for sid in SYSTEM_IDS:
        d = load_json(REG_DIR / f"{sid}.json")
        names = set()
        for key in ("common_fields", "conditional_fields", "relation_fields", "nested_fields"):
            for f in d.get(key, []):
                if f.get("name"):
                    names.add(f["name"])
        for group in d.get("type_fields", {}).values():
            for f in group:
                if f.get("name"):
                    names.add(f["name"])
        fields[sid] = sorted(names)
        types[sid] = {
            "ids": sorted({t["id"] for t in d.get("types", []) if t.get("id")}),
            "labels_zh": sorted({t["label_zh"] for t in d.get("types", []) if t.get("label_zh")}),
            "unresolved_ids": sum(1 for t in d.get("types", []) if not t.get("id")),
        }
    return fields, types


def load_predicates(vocab_path: str) -> tuple[list, list, Doc]:
    doc = Doc(vocab_path)
    controlled, legacy, section = [], [], None
    for l in doc.lines:
        s = l.strip()
        if s.startswith("types:"):
            section = "types"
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
    return sorted(set(controlled)), sorted(set(legacy)), doc


# --------------------------------------------------------------------------- 切分

def segment_examples(doc: Doc) -> list[dict]:
    """按 ````markdown 代码块切出 18 篇真实卡源稿；行号一律是原文件行号。"""
    pairs, opened = [], None
    for i, l in enumerate(doc.lines, 1):
        if l.startswith("````markdown"):
            opened = i
        elif l.startswith("````") and opened is not None:
            pairs.append((opened, i))
            opened = None
    segs = []
    for fs, fe in pairs:
        heading_line = heading = None
        example_no = None
        for i in range(fs - 1, 0, -1):
            m = EXAMPLE_HEADING.match(doc.line(i))
            if m:
                example_no, heading, heading_line = int(m.group(1)), m.group(2).strip(), i
                break
        type_line = corpus_type = None
        for i in range(fs - 1, 0, -1):
            m = TYPE_HEADING.match(doc.line(i))
            if m:
                corpus_type, type_line = m.group(1), i
                break
        sha_line = None
        for i in range(fs - 1, max(0, fs - 20), -1):
            if "原文件 SHA-256" in doc.line(i):
                sha_line = i
                break
        segs.append({
            "segment_id": f"ex-{example_no or len(segs)+1:02d}-{corpus_type or 'na'}-L{fs}-{fe}",
            "fence_start": fs, "fence_end": fe,
            "body_start": fs + 1, "body_end": fe - 1,
            "heading": heading, "heading_line": heading_line,
            "example_no": example_no,
            "corpus_type": corpus_type, "corpus_type_line": type_line,
            "origin_sha_line": sha_line,
            "origin_sha_quote": doc.line(sha_line) if sha_line else None,
        })
    return segs


def segment_chapters(doc: Doc) -> list[dict]:
    """第三步用的章/节/小节切分器。本轮章节未交付，此函数保留但未被验证。"""
    heads = []
    for i, l in enumerate(doc.lines, 1):
        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", l)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    segs, stack = [], {}
    for idx, (ln, level, title) in enumerate(heads):
        stack[level] = title
        for lv in list(stack):
            if lv > level:
                del stack[lv]
        end = (heads[idx + 1][0] - 1) if idx + 1 < len(heads) else doc.n_lines
        segs.append({
            "segment_id": f"ch-L{ln}-{end}",
            "heading": title, "heading_line": ln,
            "heading_path": [stack[k] for k in sorted(stack)],
            "body_start": ln + 1, "body_end": end,
            "corpus_type": None, "example_no": None,
            "corpus_type_line": None, "origin_sha_line": None, "origin_sha_quote": None,
        })
    return segs


# --------------------------------------------------------------------------- 四层抽取

def frontmatter_bounds(doc: Doc, start: int, end: int) -> tuple[int | None, int | None]:
    first = None
    for i in range(start, min(end, start + 5) + 1):
        if doc.line(i).strip() == "---":
            first = i
            break
    if first is None:
        return None, None
    for i in range(first + 1, end + 1):
        if doc.line(i).strip() == "---":
            return first, i
    return first, None


def extract_fields(doc: Doc, seg: dict, fm: tuple[int | None, int | None]) -> dict:
    """逐行登记 frontmatter；不解析 YAML 语义，不猜测嵌套路径。"""
    first, last = fm
    top, nested, continuations = [], [], []
    if first is None:
        return {"top": top, "nested": nested, "continuations": continuations,
                "fm_line_start": None, "fm_line_end": None}
    current_top = None
    for ln in range(first + 1, last or seg["body_end"]):
        raw = doc.line(ln)
        if not raw.strip():
            continue
        m = TOP_KEY.match(raw)
        if m:
            name, value = m.group(1), m.group(2).strip()
            current_top = name
            top.append({"name": name, "value": value or None, "source_ref": doc.ref(ln)})
            continue
        m = NEST_KEY.match(raw)
        if m:
            nested.append({
                "raw_key": m.group(1),
                "value": m.group(2).strip() or None,
                "indent": len(raw) - len(raw.lstrip(" ")),
                "is_list_item": bool(re.match(r"^\s+-\s+", raw)),
                "parent_hint": current_top,
                "source_ref": doc.ref(ln),
            })
            continue
        if raw.startswith((" ", "\t")):
            continuations.append({"line": ln, "source_ref": doc.ref(ln)})
    return {"top": top, "nested": nested, "continuations": continuations,
            "fm_line_start": first, "fm_line_end": last}


def extract_content(doc: Doc, seg: dict, body_start: int) -> dict:
    """正文分组。关系记录/关系候选整段排除：关系信息只进 relation 层。"""
    groups, bold_fields, backtick_fields, content_labels = [], [], [], []
    cur, skip = None, False

    def flush():
        nonlocal cur
        if cur:
            groups.append(cur)
            cur = None

    for ln in range(body_start, seg["body_end"] + 1):
        raw = doc.line(ln)
        s = raw.strip()
        if s.startswith("## ") or s.startswith("### "):
            flush()
            skip = bool(RELATION_HEADING.match(s))
            cur = None if skip else {
                "heading": s.lstrip("#").strip(),
                "heading_ref": doc.ref(ln), "items": [],
            }
            continue
        if not s or skip:
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if cur:
                cur["items"].append({"kind": "table_row", "cells": cells, "source_ref": doc.ref(ln)})
            # 中文表头/首列标签只观察，不映射为机器字段名
            for c in cells[:1]:
                if c and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_\[\].]*", c) and len(c) < 40:
                    content_labels.append({"label": c, "source_ref": doc.ref(ln)})
            continue
        m = BOLD_FIELD.match(raw)
        if m:
            bold_fields.append({"name": m.group(1), "source_ref": doc.ref(ln)})
        for tok in BACKTICK_FIELD.findall(raw):
            backtick_fields.append({"name": tok, "source_ref": doc.ref(ln)})
        if cur:
            cur["items"].append({"kind": "text", "text": s, "source_ref": doc.ref(ln)})
    flush()
    return {"groups": groups, "bold_fields": bold_fields,
            "backtick_fields": backtick_fields, "content_labels": content_labels}


def extract_relations(doc: Doc, seg: dict, body_start: int,
                      controlled: set, legacy: set) -> dict:
    records, notes = [], []
    in_rel = False
    for ln in range(body_start, seg["body_end"] + 1):
        raw = doc.line(ln)
        s = raw.strip()
        if s.startswith("### ") or s.startswith("## "):
            in_rel = ("关系记录" in s) or ("关系候选" in s)
            continue
        if not in_rel or not s:
            continue
        if not s.startswith("|"):
            # 源稿明写「当前没有正式关系」等状态句，如实登记，避免把 0 条误读成漏抽
            notes.append({"text": s, "source_ref": doc.ref(ln)})
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells or all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        if any(k in cells[0] for k in ("方向与关系", "关系", "字段")) and len(cells) > 1 and "关联知识元" in cells[1]:
            continue
        direction_cell = cells[0]
        target_cell = cells[1] if len(cells) > 1 else ""
        evidence_cell = cells[2] if len(cells) > 2 else ""
        dm = DIRECTION_MARK.match(direction_cell)
        preds = [t for t in BACKTICK_FIELD.findall(direction_cell)]
        links = [{"text": a, "path_raw": b} for a, b in MD_LINK.findall(target_cell)]
        records.append({
            "direction_marker_observed": dm.group(1) if dm else None,
            "relation_text": direction_cell,
            "target_text": target_cell,
            "target_links": links,
            "target_local_asset": False,
            "target_path_note": "原项目相对链接，仅作原文记录；不冒充本知识库可访问资产",
            "evidence_text": evidence_cell,
            "predicate_candidates": preds,
            "controlled_vocab_hit": [p for p in preds if p in controlled],
            "legacy_vocab_hit": [p for p in preds if p in legacy],
            "uncontrolled_candidates": [p for p in preds if p not in controlled and p not in legacy],
            "status": "pending_agent_review",
            "status_note": "脚本不判方向、不判关系成立、不自动建边（手册 L202 / L714 / relation-types.md 二）",
            "source_ref": doc.ref(ln),
        })
    return {"records": records, "count": len(records), "section_notes": notes}


def extract_evidence(doc: Doc, seg: dict, fm: dict, body_start: int,
                     controlled: set) -> dict:
    source_records = [
        {"raw_key": n["raw_key"], "value": n["value"], "parent_hint": n["parent_hint"],
         "indent": n["indent"], "is_list_item": n["is_list_item"], "source_ref": n["source_ref"]}
        for n in fm["nested"]
        if n["raw_key"] in EVIDENCE_KEYS and n["parent_hint"] not in RELATION_KEYS
    ]
    figures = []
    for ln in range(body_start, seg["body_end"] + 1):
        raw = doc.line(ln)
        m = FIG_PAT.search(raw)
        if m:
            figures.append({"matched_token": m.group(1), "source_ref": doc.ref(ln)})
    return {
        "source_records": source_records,
        "source_record_count": len(source_records),
        "continuation_lines": fm["continuations"],
        "figure_observations": figures,
        "figure_observation_count": len(figures),
        "figure_note": "字面匹配到的图号/图注/图版/image_assets 字样；可能含非图示语境（如书目题名中的「插图」类词已排除「插图者」），仍需 Agent 语义复核。仅观测，不造图、不造路径、不新增类型、不视为图示资产。",
        "origin_fingerprint_ref": doc.ref(seg["origin_sha_line"]) if seg.get("origin_sha_line") else None,
        "origin_fingerprint_note": "examples.md L3 明写「指纹不代表事实已核验」；此处只回读原文，不作核验结论。",
    }


# --------------------------------------------------------------------------- 对齐观察

def nested_key_observations(nested: list[dict], reg_fields: dict) -> dict:
    """嵌套短键只做「登记表路径后缀」候选对应，不推断、不裁决、不写入卡字段。"""
    all_paths = sorted({n for pool in reg_fields.values() for n in pool})
    obs, capitalized = {}, []
    for n in nested:
        k = n["raw_key"]
        # 多行 original_quotes 文本中会有 "Bibliography:" / "Academy:" 这类词，
        # 机械解析无法与 YAML 键区分；排除但如实计数，不静默丢弃。
        if re.match(r"^[A-Z]", k):
            capitalized.append({"raw_key": k, "source_ref": n["source_ref"]})
            continue
        cands = [p for p in all_paths
                 if p == k or p.endswith("." + k) or p.endswith("[]." + k)]
        row = obs.setdefault(k, {"count": 0, "paths": set(), "refs": []})
        row["count"] += 1
        row["paths"].update(cands)
        row["refs"].append(n["source_ref"])
    return {
        "basis": "源稿 frontmatter 只写出短键（如 citation / doc_id），未写出完整路径。下列路径是第一步 FieldSpec.name 中真实存在、且以该短键结尾的条目，属候选对应；不裁决、不推断路径、不写回卡字段。",
        "noise_handling": "多行引文文本含 'Word:' 形式，机械解析无法与 YAML 键区分。首字母大写 token 已排除并计入 capitalized_tokens_excluded；candidate_registered_paths 为空的短键标为 no_registered_path_candidates。两类都需 Agent 复核，不进缺口池、不据此认定字段缺口。",
        "capitalized_tokens_excluded_count": len(capitalized),
        "capitalized_tokens_excluded_sample": capitalized[:5],
        "full_refs_location": "全部原文行见 layers.evidence.source_records；此处 sample_refs 仅抽样 2 条以控制体积。",
        "keys": [{"raw_key": k, "occurrences": v["count"],
                  "candidate_registered_paths": sorted(v["paths"]),
                  "has_registered_path_candidate": bool(v["paths"]),
                  "sample_refs": v["refs"][:2]} for k, v in sorted(obs.items())],
    }


def align_fields(names: list[str], reg_fields: dict) -> dict:
    per_system, unregistered = {}, {}
    for sid, pool in reg_fields.items():
        hit = sorted(n for n in names if n in pool)
        miss = sorted(n for n in names if n not in pool)
        per_system[sid] = {"hit": hit, "hit_count": len(hit),
                           "not_registered": miss, "not_registered_count": len(miss)}
    for n in names:
        if all(n not in pool for pool in reg_fields.values()):
            unregistered[n] = [sid for sid in reg_fields]  # 全部体系都未登记
    return {"per_system": per_system, "unregistered_in_all_systems": sorted(unregistered)}


def align_type(tvalue: str | None, reg_types: dict) -> dict:
    out = {}
    for sid, t in reg_types.items():
        out[sid] = {
            "exact_id_match": bool(tvalue and tvalue in t["ids"]),
            "stated_ids": t["ids"],
            "unresolved_id_count": t["unresolved_ids"],
            "note": "精确字符串比对；未匹配不推断、不改名。文档未写出英文 id 的类型保持 null。",
        }
    return {"observed_type_value": tvalue, "per_system": out,
            "mapped_systems": [s for s, v in out.items() if v["exact_id_match"]],
            "unmapped_systems": [s for s, v in out.items() if not v["exact_id_match"]]}


# --------------------------------------------------------------------------- 单卡适配

def adapt_segment(doc: Doc, seg: dict, active: dict, reg_fields: dict,
                  reg_types: dict, controlled: set, legacy: set, mode: str) -> dict:
    first, last = frontmatter_bounds(doc, seg["body_start"], seg["body_end"])
    fm = extract_fields(doc, seg, (first, last))
    body_start = (last + 1) if last else seg["body_start"]

    meta_fields = [f for f in fm["top"] if f["name"] not in EVIDENCE_KEYS | RELATION_KEYS]
    rel_keys = [f for f in fm["top"] if f["name"] in RELATION_KEYS]
    type_field = next((f for f in meta_fields if f["name"] == "type"), None)
    type_value = type_field["value"] if type_field else None

    metadata = {
        "observed_fields": meta_fields,
        "type_observation": align_type(type_value, reg_types),
        "corpus_type_observation": {
            "value": seg.get("corpus_type"),
            "source_ref": doc.ref(seg["corpus_type_line"]) if seg.get("corpus_type_line") else None,
            "note": "切分标题中的类型标记，来自真实语料；与 frontmatter type 不一致时只报告，不裁决。",
        },
    }
    content = extract_content(doc, seg, body_start)
    relation = extract_relations(doc, seg, body_start, controlled, legacy)
    relation["frontmatter_relation_keys"] = rel_keys
    relation["frontmatter_relation_observations"] = [
        {"raw_key": n["raw_key"], "value": n["value"], "parent_hint": n["parent_hint"],
         "source_ref": n["source_ref"]}
        for n in fm["nested"] if n["parent_hint"] in RELATION_KEYS
    ]
    evidence = extract_evidence(doc, seg, fm, body_start, controlled)

    stated = set()
    excluded_tokens = []
    for f in meta_fields:
        stated.add(f["name"])
    for f in content["bold_fields"] + content["backtick_fields"]:
        n = f["name"]
        if FILE_TOKEN_SUFFIX.search(n):
            excluded_tokens.append({"name": n, "reason": "文件名/路径 token，不是字段名",
                                    "source_ref": f["source_ref"]})
            continue
        stated.add(n)
    stated.discard("")
    field_alignment = align_fields(sorted(stated), reg_fields)
    field_alignment["content_labels_observed_not_mapped"] = content["content_labels"]
    field_alignment["filename_tokens_excluded"] = excluded_tokens
    field_alignment["nested_key_observations"] = nested_key_observations(fm["nested"], reg_fields)

    status_fields = [f for f in meta_fields if f["name"] in
                     ("evidence_status", "confidence", "consensus", "status")]
    ledger = {
        "unit_id": seg["segment_id"],
        "mode": mode,
        "observed_source_status": status_fields,
        "my_agent_decision": "pending",
        "decision_basis": "脚本不判准入（手册 L202）；active_system_id 未选定；pending 不得当作 admit（L713、L861）。",
        "not_a_formal_card": True,
        "mention_table": None,
    }

    refs = []

    def collect(node):
        if isinstance(node, dict):
            if {"path", "sha256", "line", "quote"} <= set(node):
                refs.append(node)
            else:
                for v in node.values():
                    collect(v)
        elif isinstance(node, list):
            for v in node:
                collect(v)

    card = {
        "unit_id": seg["segment_id"],
        "mode": mode,
        "not_a_formal_card": True,
        "system_binding": {
            "active_system_id": active.get("active_system_id"),
            "note": "未替用户选定基线；四类体系的字段/类型对齐均为并列观察，不构成裁决。",
        },
        "source": {
            "source_id": "pnp-examples-corpus" if mode == "selftest" else "chapter-source",
            "path": doc.rel, "sha256": doc.sha256, "bytes": doc.size,
            "line_start": seg["fence_start"] if "fence_start" in seg else seg["heading_line"],
            "line_end": seg["fence_end"] if "fence_end" in seg else seg["body_end"],
            "heading": seg["heading"],
            "heading_ref": doc.ref(seg["heading_line"]) if seg.get("heading_line") else None,
            "example_no": seg.get("example_no"),
            "corpus_type": seg.get("corpus_type"),
            "heading_path": seg.get("heading_path"),
        },
        "layers": {"metadata": metadata, "content": content,
                   "relation": relation, "evidence": evidence},
        "field_alignment": field_alignment,
        "stated_field_names": sorted(stated),
        "ledger_entry": ledger,
    }
    collect(card)  # 口径与 validate_units.py 一致：整张卡的所有 SourceRef
    card["source_refs_count"] = len(refs)
    return card


# --------------------------------------------------------------------------- 报告

def build_gaps(cards: list[dict], reg_fields: dict, controlled: set, legacy: set) -> dict:
    thr = {
        "unregistered_fields": "手册 8.5 L536：字段缺口进候选池，攒够 ≥5 个对象再转正",
        "unmapped_types": "手册 8.5 L535：先入 Other 池，攒够同类再涌现；不得为单个案例新增",
        "predicate_gaps": "手册 8.5 L537：攒够 ≥5 条或跨 3 来源再评估",
        "figure_field_observations": "四套体系均未把示例图列为独立类型；若反复出现结构性需求再入池审查",
    }
    fields, types, preds, unclassifiable = {}, {}, {}, []
    for c in cards:
        for n in c["field_alignment"]["unregistered_in_all_systems"]:
            fields.setdefault(n, []).append(c["unit_id"])
        tv = c["layers"]["metadata"]["type_observation"]["observed_type_value"]
        for sid in c["layers"]["metadata"]["type_observation"]["unmapped_systems"]:
            types.setdefault(f"{tv} @ {sid}", []).append(c["unit_id"])
        if tv is None:
            unclassifiable.append({"unit_id": c["unit_id"], "reason": "来源未写出 type 值"})
        for r in c["layers"]["relation"]["records"]:
            for p in r["uncontrolled_candidates"]:
                preds.setdefault(p, []).append(c["unit_id"])
    fig_count = sum(c["layers"]["evidence"]["figure_observation_count"] for c in cards)
    return {
        "generated_at": stamp(),
        "note": "缺口只入池、不删除、不自动晋升；引擎不裁决。本池来自 selftest 语料回读，不计入正式运行的门槛统计。",
        "pools": [
            {"gap_kind": "unregistered_fields", "threshold": thr["unregistered_fields"],
             "status": "in_pool", "count": len(fields),
             "items": [{"field": k, "unit_count": len(v), "unit_ids": v[:20]} for k, v in sorted(fields.items())]},
            {"gap_kind": "unmapped_types", "threshold": thr["unmapped_types"],
             "status": "in_pool", "count": len(types),
             "items": [{"type_at_system": k, "unit_count": len(v), "unit_ids": v[:20]} for k, v in sorted(types.items())]},
            {"gap_kind": "predicate_gaps", "threshold": thr["predicate_gaps"],
             "status": "in_pool", "count": len(preds),
             "items": [{"predicate": k, "unit_count": len(v), "unit_ids": v[:20]} for k, v in sorted(preds.items())]},
            {"gap_kind": "unclassifiable_objects", "threshold": thr["unmapped_types"],
             "status": "in_pool", "count": len(unclassifiable), "items": unclassifiable},
            {"gap_kind": "missing_evidence", "threshold": "有值必有出处；缺失即 FAIL，不进池",
             "status": "in_pool", "count": 0, "items": [],
             "note": "由 validate_units.py 逐条校验；此处不预填。"},
            {"gap_kind": "figure_field_observations", "threshold": thr["figure_field_observations"],
             "status": "in_pool", "count": fig_count,
             "items": [{"note": "来源中观测到的图号/图注/image_assets 字样总条数；逐条原文见各卡 layers.evidence.figure_observations"}],
             "controlled_predicate_count": len(controlled), "legacy_predicate_count": len(legacy)},
        ],
    }


def unit_index_md(cards: list[dict]) -> str:
    out = [
        "# 第二步 · 真实语料回读索引（SELFTEST，非正式卡库）",
        "",
        "> 输入是磁盘上真实存在的 `知识元分析/PNP-KU/examples.md`（18 篇完整卡片源稿）。",
        "> 下表每一行都对应原文件的一段真实行区间；**这些不是你设计史知识库里的知识元**，",
        "> 而是用来验证「具体知识元适配引擎」的回归夹具。`not_a_formal_card = true`。",
        "",
        "| # | 真实对象（源稿标题） | 源稿 type | 行区间 | 元数据字段 | 内容分组 | 关系记录 | 证据行 | 图观测 | SourceRef |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for i, c in enumerate(cards, 1):
        s, L = c["source"], c["layers"]
        tv = L["metadata"]["type_observation"]["observed_type_value"] or "未写出"
        out.append(
            f"| {i} | {(s['heading'] or '?').replace('|', '／')} | `{tv}` | "
            f"L{s['line_start']}–L{s['line_end']} | {len(L['metadata']['observed_fields'])} | "
            f"{len(L['content']['groups'])} | {L['relation']['count']} | "
            f"{L['evidence']['source_record_count']} | {L['evidence']['figure_observation_count']} | "
            f"{c['source_refs_count']} |"
        )
    out += ["", f"合计 {len(cards)} 张候选卡；全部 `my_agent_decision = pending`（脚本不判准入）。", ""]
    return "\n".join(out)


def field_observations_md(cards: list[dict], reg_fields: dict, gaps: dict) -> str:
    out = [
        "# 第二步 · 字段 / 类型 / 谓词对齐观察（基于真实语料，不裁决）",
        "",
        "> 对齐方式只有**精确字符串匹配**：把源稿里明确写出的 ASCII 字段名，",
        "> 与第一步四套体系 `FieldSpec.name` 逐一比对；中文标签只观察不映射。",
        "> 未命中即记为缺口，**不改名、不补英文 id、不新增字段**。",
        "",
        "## 1. 四套体系的字段命中（按卡合计）",
        "",
        "| 体系 | 登记字段总数 | 本次观测到的字段名数 | 命中数 | 命中率 |",
        "|---|---:|---:|---:|---:|",
    ]
    all_names = sorted({n for c in cards for n in c["stated_field_names"]})
    for sid, pool in reg_fields.items():
        hit = sum(1 for n in all_names if n in pool)
        out.append(f"| `{sid}` | {len(pool)} | {len(all_names)} | {hit} | "
                   f"{(hit / len(all_names) * 100 if all_names else 0):.1f}% |")
    out += ["", "> 说明：这批 PNP 卡正文用**中文表格**登记内容，没有写出 ASCII 粗体字段名；",
            "> 因此 `stated_field_names` 只来自 frontmatter 顶层键，命中率高**不代表字段体系已被完整验证**。",
            "> 嵌套字段见 2.5 节的短键候选对应；中文标签只观察、不映射。", "",
            "## 2. 源稿写出、但四套体系都未登记的字段名（进缺口池）", ""]
    unreg = gaps["pools"][0]["items"]
    if unreg:
        out.append("| 字段名 | 出现卡数 |")
        out.append("|---|---:|")
        for x in unreg:
            out.append(f"| `{x['field']}` | {x['unit_count']} |")
    else:
        out.append("无。")
    excl = sorted({x["name"] for c in cards
                   for x in c["field_alignment"]["filename_tokens_excluded"]})
    out += ["", f"机械排除的反引号 token（文件名而非字段名）：{', '.join('`'+e+'`' for e in excl) or '无'}。", ""]

    nk = {}
    for c in cards:
        for k in c["field_alignment"]["nested_key_observations"]["keys"]:
            row = nk.setdefault(k["raw_key"], {"occ": 0, "paths": set()})
            row["occ"] += k["occurrences"]
            row["paths"].update(k["candidate_registered_paths"])
    cap = sum(c["field_alignment"]["nested_key_observations"]["capitalized_tokens_excluded_count"]
              for c in cards)
    out += ["## 2.5 嵌套短键 → 第一步登记路径（候选对应，不裁决）", "",
            "> 源稿 frontmatter 只写出短键（如 `citation`、`doc_id`），没有写完整路径。",
            "> 下表路径都是第一步 `FieldSpec.name` 里真实存在的字符串，属后缀同现观察；",
            "> **不是等价断言，不推断路径，也不会写回卡的字段**。",
            f"> 另有 {cap} 处首字母大写 token（多行引文里的 `Bibliography:` 一类）被机械排除，已如实计数；",
            "> 「有候选 = 否」的短键同样可能是引文文本，需 Agent 复核，不据此认定字段缺口。", "",
            "| 短键 | 出现次数 | 第一步登记的路径（真实字符串） | 有候选 |", "|---|---:|---|---|"]
    for k, v in sorted(nk.items()):
        out.append(f"| `{k}` | {v['occ']} | "
                   f"{', '.join('`'+p+'`' for p in sorted(v['paths'])) or '无'} | "
                   f"{'是' if v['paths'] else '否（需复核）'} |")
    out += ["", "## 3. 类型标记对齐（只用精确 id 匹配）", "",
            "| 源稿 type | 精确命中的体系 | 未命中的体系 | 出现卡数 |", "|---|---|---|---:|"]
    tmap = {}
    for c in cards:
        t = c["layers"]["metadata"]["type_observation"]
        key = t["observed_type_value"] or "未写出"
        tmap.setdefault(key, []).append(t)
    for k, v in sorted(tmap.items()):
        out.append(f"| `{k}` | {', '.join('`'+s+'`' for s in v[0]['mapped_systems']) or '无'} | "
                   f"{', '.join('`'+s+'`' for s in v[0]['unmapped_systems']) or '无'} | {len(v)} |")
    out += ["", "> 文档没写出英文 id 的类型保持 `null`（第一步 `unresolved_ids` 列），不按常识补。", "",
            "## 4. 关系谓词（受控表逐字比对）", ""]
    tot = sum(c["layers"]["relation"]["count"] for c in cards)
    hit = sum(len(r["controlled_vocab_hit"]) for c in cards for r in c["layers"]["relation"]["records"])
    leg = sum(len(r["legacy_vocab_hit"]) for c in cards for r in c["layers"]["relation"]["records"])
    un = sum(len(r["uncontrolled_candidates"]) for c in cards for r in c["layers"]["relation"]["records"])
    zero = [c["unit_id"] for c in cards if c["layers"]["relation"]["count"] == 0]
    fmr = sum(len(c["layers"]["relation"]["frontmatter_relation_observations"]) for c in cards)
    out += [f"- 关系记录行：{tot}；受控谓词命中：{hit}；legacy 命中：{leg}；未受控候选：{un}。",
            "- 受控表来源：`COPYS(1)/.../relation-types.yml`，只读比对；方向符号（`←/→/↔`）只记录原文，不判语义。",
            "- 所有关系状态一律 `pending_agent_review`，不自动建边、不为连关系造端点。",
            f"- frontmatter `relations:` 下逐行登记的关系字段：{fmr} 行，见各卡 "
            "`layers.relation.frontmatter_relation_observations`（只登记原文，不判方向、不判成立）。",
            f"- 关系记录为 0 的卡共 {len(zero)} 张；源稿在这些卡的「关系记录」下写明「当前没有正式关系…」，"
            "原文已存入各卡 `layers.relation.section_notes`，**不是漏抽**。", "",
            "## 5. 示例图观测", ""]
    fig = sum(c["layers"]["evidence"]["figure_observation_count"] for c in cards)
    out += [f"- 字面匹配到的图号／图注／图版／`image_assets` 字样：{fig} 条，逐条带行号与原文，见各卡 `layers.evidence.figure_observations`。",
            "- **这是字面观测，可能仍含非图示语境，需 Agent 语义复核**；不是图示资产登记。",
            "- 第三步交付章节后才按「图示证据资产」处理：不造图、不造路径、不新增类型。", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- 主流程

def run_selftest(active: dict) -> dict:
    manifest = load_json(STEP2 / "source-manifest.json")
    corpus_src = next(s for s in manifest["sources"] if s["role"] == "corpus")
    vocab_src = next(v for v in manifest["controlled_vocabularies"])
    doc = Doc(corpus_src["path"])
    controlled, legacy, vdoc = load_predicates(vocab_src["path"])
    reg_fields, reg_types = load_registry()
    segs = segment_examples(doc)
    cards = [adapt_segment(doc, s, active, reg_fields, reg_types,
                           set(controlled), set(legacy), "selftest") for s in segs]

    for p in (CORPUS_UNITS, REPORTS, FORMAL_UNITS):
        p.mkdir(parents=True, exist_ok=True)
    for old in CORPUS_UNITS.glob("*.json"):
        old.unlink()
    for c in cards:
        dump_json(CORPUS_UNITS / f"{c['unit_id']}.json", c)

    ledger = {
        "mode": "selftest",
        "not_a_formal_card": True,
        "generated_at": stamp(),
        "decision_summary": {"admit": 0, "pending": len(cards), "reject": 0},
        "why_pending": "脚本不判准入（手册 L202）；active_system_id 未选定；reject 仅在角色不可建卡或断言与端点皆无时由 Agent 判定。",
        "entries": [c["ledger_entry"] for c in cards],
    }
    gaps = build_gaps(cards, reg_fields, set(controlled), set(legacy))
    dump_json(CORPUS / "ledger.json", ledger)
    dump_json(CORPUS / "gaps.json", gaps)
    (CORPUS / "UNIT-INDEX.md").write_text(unit_index_md(cards) + "\n", encoding="utf-8")
    (CORPUS / "FIELD-OBSERVATIONS.md").write_text(field_observations_md(cards, reg_fields, gaps) + "\n", encoding="utf-8")

    stats = {
        "mode": "selftest", "status": "OK", "generated_at": stamp(),
        "source": {"path": doc.rel, "sha256": doc.sha256, "bytes": doc.size, "lines": doc.n_lines},
        "controlled_vocab": {"path": vdoc.rel, "sha256": vdoc.sha256,
                             "types": len(controlled), "legacy": len(legacy)},
        "registry_field_counts": {k: len(v) for k, v in reg_fields.items()},
        "segments": len(segs), "cards": len(cards),
        "source_refs": sum(c["source_refs_count"] for c in cards),
        "relation_records": sum(c["layers"]["relation"]["count"] for c in cards),
        "figure_observations": sum(c["layers"]["evidence"]["figure_observation_count"] for c in cards),
        "formal_cards_written": 0,
        "active_system_id": active.get("active_system_id"),
    }
    dump_json(REPORTS / "adaptation-stats.json", stats)
    log = [
        "# 第二步 · 适配运行记录", "",
        f"- 运行时间：{stats['generated_at']}",
        f"- 模式：`selftest`（真实语料回读，非正式建卡）",
        f"- 来源：`{doc.rel}`，{doc.n_lines} 行 / {doc.size} 字节 / sha256 `{doc.sha256}`",
        f"- 受控谓词表：`{vdoc.rel}`，{len(controlled)} 个 type + {len(legacy)} 个 legacy",
        f"- 切分：{len(segs)} 个真实卡源稿代码块 → {len(cards)} 张候选卡",
        f"- SourceRef 合计：{stats['source_refs']}；关系记录行：{stats['relation_records']}；图相关观测：{stats['figure_observations']}",
        f"- 正式卡库 `units/` 写入：0 张（保持空）",
        f"- 基线：`active_system_id = {active.get('active_system_id')}`，未替用户选定",
        "", "## 每卡明细", "",
        "| unit_id | 行区间 | 元数据 | 内容分组 | 关系 | 证据行 | 图观测 | SourceRef |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c in cards:
        L, s = c["layers"], c["source"]
        log.append(f"| `{c['unit_id']}` | L{s['line_start']}–L{s['line_end']} | "
                   f"{len(L['metadata']['observed_fields'])} | {len(L['content']['groups'])} | "
                   f"{L['relation']['count']} | {L['evidence']['source_record_count']} | "
                   f"{L['evidence']['figure_observation_count']} | {c['source_refs_count']} |")
    log += ["", "## 未决项（如实保留）", "",
            "- 四套体系差异未裁决；字段/类型对齐只是并列观察。",
            "- 所有卡 `my_agent_decision = pending`；脚本不判类型、准入与关系方向。",
            "- 章节来源未交付，`--mode ingest` 当前空转。", ""]
    (REPORTS / "adaptation-log.md").write_text("\n".join(log), encoding="utf-8")
    return stats


def run_ingest(active: dict, args) -> dict:
    """正式建卡入口。当前基线未选 + 章节未交付，必须如实空转。"""
    inv_path = AGENT / "sources" / "chapter-inventory.json"
    inv = load_json(inv_path) if inv_path.is_file() else {"file_count": 0}
    sid = args.system or active.get("active_system_id")
    blockers = []
    if not sid:
        blockers.append("active-types.json.active_system_id = null 且未传 --system；不得启动正式建卡（type-spec.schema.json hard rule）。")
    if not args.source and inv.get("file_count", 0) == 0:
        blockers.append("sources/chapter-inventory.json 记录 file_count: 0；用户说明第三步才交付设计史章节。")
    status = {
        "mode": "ingest", "generated_at": stamp(),
        "active_system_id": active.get("active_system_id"), "requested_system": args.system,
        "chapter_file_count": inv.get("file_count", 0),
        "requested_source": args.source,
        "status": "NO_INPUT" if blockers else "READY",
        "blockers": blockers,
        "cards_written": 0,
        "note": "本模式不生成任何具体知识元；没有已登记来源就不切分、不建卡、不补造内容。",
    }
    dump_json(REPORTS / "ingest-status.json", status)
    return status


def main() -> int:
    ap = argparse.ArgumentParser(description="my-agent 第二步：具体知识元自动化适配（机械层）")
    ap.add_argument("--mode", choices=["selftest", "ingest"], default="selftest")
    ap.add_argument("--system", choices=SYSTEM_IDS, default=None,
                    help="显式指定生效体系；不指定则读 active-types.json")
    ap.add_argument("--source", default=None,
                    help="第三步交付的章节文本，路径相对知识库根目录；须已在 sources/ 登记")
    args = ap.parse_args()
    active = load_json(REG_DIR / "active-types.json")
    try:
        stats = run_selftest(active) if args.mode == "selftest" else run_ingest(active, args)
    except (FileNotFoundError, KeyError, IndexError) as e:
        print(f"[FAIL] {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
