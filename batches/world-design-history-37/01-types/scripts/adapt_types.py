#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent / 第一步：知识元类型自动化适配引擎。

职责边界（机械层）：
  从 source-registry.json 登记的**真实文件**中，按 adapt-profiles.json 抽取
  「知识元类型」与「知识元内容与字段」，每条产出附 源文件 + 真实行号 + 原文行。

明确不做：
  - 不推断文档未写出的类型、字段、英文 id、枚举值；
  - 不把不同体系合并成一套「标准类型」；
  - 不生成任何具体知识元（那是第二步）；
  - 不读取设计史章节 PDF（第三步由用户提供后再接入）；
  - 不替用户选定生效体系（active-types.json 默认 null）。

用法：
  python -X utf8 adapt_types.py            # 生成 registry/ 与 reports/
  python -X utf8 adapt_types.py --dry-run  # 只打印统计，不写文件
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE = Path(__file__).resolve().parents[2]          # my-agent/
TYPES_DIR = BASE / "01-types"
REGISTRY_DIR = TYPES_DIR / "registry"
REPORTS_DIR = TYPES_DIR / "reports"
ROOT = (BASE / json.loads((TYPES_DIR / "source-registry.json").read_text(encoding="utf-8"))["knowledge_base_root"]).resolve()

SOURCE_REGISTRY = json.loads((TYPES_DIR / "source-registry.json").read_text(encoding="utf-8"))
PROFILE_SET = json.loads((TYPES_DIR / "adapt-profiles.json").read_text(encoding="utf-8"))
REQUIREMENTS = set(PROFILE_SET["requirements_enum"])

BACKTICK_TOKEN = re.compile(r"`([^`]+)`")
FIELD_KEY = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*:")
BOLD_KEY = re.compile(r"\*\*([a-z_][a-z0-9_]*)\*\*\s*:")
NUMBERED = re.compile(r"^\s*\d+\.\s+")
SEPARATOR = re.compile(r"^:?-{2,}:?$")
ZH = r"[\u4e00-\u9fa5]"
ALIAS_PATTERNS = [
    re.compile(r"(?P<zh>" + ZH + r"{2,12})[（(](?P<en>[a-z_]{3,24})[）)]"),
    re.compile(r"`(?P<en>[a-z_]{3,24})`\s*[（(](?P<zh>" + ZH + r"{2,12})[）)]"),
    re.compile(r"(?P<zh>" + ZH + r"{2,12})\s*`(?P<en>[a-z_]{3,24})`"),
]
TYPE_ID_TOKEN = re.compile(r"[a-z_][a-z0-9_]*")
# 允许来源明确写出的字段路径，如 sources[].citation、relations[].relation_type
FIELD_PATH_TOKEN = re.compile(r"[a-z_][a-z0-9_]*(?:\[\])?(?:\.[a-z_][a-z0-9_]*(?:\[\])?)*")

PLACEHOLDER_PATTERNS = ["<", "TODO", "待补", "None", "暂无", "待定"]


# --------------------------------------------------------------------------- 文件层
class DocCache:
    """只读缓存：文件不存在就失败，绝不猜内容。"""

    def __init__(self, root: Path):
        self.root = root
        self._cache: dict[str, dict] = {}

    def get(self, rel: str) -> dict:
        if rel in self._cache:
            return self._cache[rel]
        path = self.root / rel
        if not path.is_file():
            raise SystemExit(f"[FATAL] 登记的源文件不存在，停止适配（不猜内容）：{rel}\n  解析为：{path}")
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        item = {
            "path": rel,
            "abs_path": str(path),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "lines": text.splitlines(),
        }
        self._cache[rel] = item
        return item

    def all(self) -> list[dict]:
        return list(self._cache.values())


def ref(doc: dict, idx: int) -> dict:
    """单行的溯源引用：真实行号 + 逐字原文。"""
    return {
        "path": doc["path"],
        "sha256": doc["sha256"],
        "line": idx + 1,
        "quote": doc["lines"][idx],
    }


def refs(doc: dict, idxs: list[int]) -> list[dict]:
    return [ref(doc, i) for i in idxs]


def block_ref(doc: dict, start: int, end: int) -> dict:
    return {
        "path": doc["path"],
        "sha256": doc["sha256"],
        "line_start": start + 1,
        "line_end": end,
        "quote": "\n".join(doc["lines"][start:end]).strip(),
    }


def find_span(lines: list[str], anchor: str, mode: str, stops: list[str], max_lines: int) -> tuple[int, int]:
    hit = None
    for i, line in enumerate(lines):
        s = line.strip()
        ok = (s == anchor) if mode == "exact" else (anchor in s) if mode == "contains" else s.startswith(anchor)
        if ok:
            hit = i
            break
    if hit is None:
        raise ValueError(f"anchor 未命中：{anchor!r} (mode={mode})")
    end = min(len(lines), hit + 1 + max_lines)
    for j in range(hit + 1, end):
        s = lines[j].strip()
        if any(s.startswith(p) for p in stops):
            end = j
            break
    return hit, end


def table_rows(doc: dict, start: int, end: int) -> list[tuple[list[str], int, str]]:
    """返回 (cells, 行索引, 原文行)，自动跳过 Markdown 表头与分隔行。"""
    rows: list[tuple[list[str], int, str]] = []
    for i in range(start, end):
        raw = doc["lines"][i]
        if not raw.strip().startswith("|"):
            continue
        cells = [c.strip() for c in raw.strip().strip("|").split("|")]
        rows.append((cells, i, raw))
    sep_idx = {n for n, (cells, _, _) in enumerate(rows) if cells and all(SEPARATOR.match(c) for c in cells)}
    skip = set(sep_idx)
    for n in sep_idx:
        if n > 0:
            skip.add(n - 1)  # 分隔行前一行是表头
    return [rows[n] for n in range(len(rows)) if n not in skip]


def fenced_lines(doc: dict, start: int, end: int) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    inside = False
    for i in range(start, end):
        raw = doc["lines"][i]
        if raw.strip().startswith("```"):
            inside = not inside
            continue
        if inside and raw.strip():
            out.append((i, raw.strip()))
    return out


def cell_field_name(cell: str) -> str | None:
    m = BACKTICK_TOKEN.search(cell)
    if m and FIELD_PATH_TOKEN.fullmatch(m.group(1).strip()):
        return m.group(1).strip()
    s = cell.strip()
    if FIELD_PATH_TOKEN.fullmatch(s):
        return s
    return None


def cell_all_field_names(cell: str) -> list[str]:
    return [t.strip() for t in BACKTICK_TOKEN.findall(cell) if FIELD_PATH_TOKEN.fullmatch(t.strip())]


def make_field(name: str | None, raw_label: str, definition: str, requirement: str,
               basis: str, layer: str, source_refs: list[dict], extra: dict | None = None) -> dict:
    if requirement not in REQUIREMENTS:
        raise ValueError(f"非法 requirement：{requirement}")
    item = {
        "name": name,
        "name_status": "stated_in_source" if name else "not_stated_in_source",
        "raw_label": raw_label,
        "definition": definition,
        "requirement": requirement,
        "requirement_basis": basis,
        "layer": layer,
        "source_refs": source_refs,
    }
    if extra:
        item.update(extra)
    return item


# --------------------------------------------------------------------------- 别名观测
def observe_aliases(doc_cache: DocCache) -> tuple[list[dict], dict[str, list[str]]]:
    """仅从登记文档里的中英同现观测别名；不内置任何人工映射表。"""
    pairs: list[dict] = []
    for sysdef in SOURCE_REGISTRY["systems"]:
        for d in sysdef["documents"]:
            if d["role"] != "rule":
                continue
            doc = doc_cache.get(d["path"])
            for i, line in enumerate(doc["lines"]):
                for pat in ALIAS_PATTERNS:
                    for m in pat.finditer(line):
                        zh, en = m.group("zh").strip(), m.group("en").strip()
                        if not TYPE_ID_TOKEN.fullmatch(en):
                            continue
                        pairs.append({"zh": zh, "en": en, "source_ref": ref(doc, i)})
    zh2en: dict[str, set[str]] = {}
    for p in pairs:
        zh2en.setdefault(p["zh"], set()).add(p["en"])
    return pairs, {k: sorted(v) for k, v in zh2en.items()}


# --------------------------------------------------------------------------- 抽取
def expand(ex: dict) -> list[dict]:
    if "repeat" not in ex:
        return [ex]
    out = []
    for r in ex["repeat"]:
        e = {k: v for k, v in ex.items() if k != "repeat"}
        e.update(r)
        e["id"] = f"{ex['id']}::{r.get('type_hint', 'x')}"
        out.append(e)
    return out


def empty_system(sysdef: dict, doc_cache: DocCache) -> dict:
    return {
        "system_id": sysdef["system_id"],
        "label": sysdef["label"],
        "origin": sysdef["origin"],
        "documents": [],
        "types": [],
        "structure_nodes": [],
        "deprecated_types": [],
        "common_fields": [],
        "conditional_fields": [],
        "type_fields": {},
        "content_groups": {},
        "relation_fields": [],
        "nested_fields": [],
        "content_sections": [],
        "admission_questions": [],
        "decision_rules": [],
        "type_field_observations": [],
        "enum_observations": [],
        "sub_type_enums": [],
        "extraction_log": [],
        "unresolved": [],
    }


def apply_ex(system: dict, ex: dict, doc_cache: DocCache, aliases: dict[str, list[str]]) -> None:
    doc = doc_cache.get(ex["path"])
    lines = doc["lines"]
    mode = ex.get("anchor_mode", "startswith")
    stops = ex.get("stop_prefixes", [])
    max_lines = ex.get("max_lines", 220)
    kind = ex["kind"]
    emit = ex["emit"]
    columns = ex.get("columns", {})
    basis = ex.get("requirement_basis", "")
    layer = ex.get("layer", "unspecified")
    type_hint = ex.get("type_hint")
    req_default = ex.get("requirement", "unspecified")
    log = {"id": ex["id"], "path": ex["path"], "kind": kind, "emit": emit, "items": 0, "span": None}

    try:
        start, end = find_span(lines, ex["anchor"], mode, stops, max_lines)
    except ValueError as e:
        system["unresolved"].append({"id": ex["id"], "reason": str(e)})
        log["error"] = str(e)
        system["extraction_log"].append(log)
        return
    log["span"] = [start + 1, end]

    def add(target: str, item: dict, key: str | None = None):
        if key is not None:
            system.setdefault(target, {}).setdefault(key, []).append(item)
        else:
            system.setdefault(target, []).append(item)
        log["items"] += 1

    # ---- 表格类 ----
    if kind == "table":
        rows = table_rows(doc, start, end)
        for cells, i, raw in rows:
            def col(name: str) -> str:
                idx = columns.get(name)
                return cells[idx] if idx is not None and idx < len(cells) else ""

            sr = [ref(doc, i)]
            if emit == "types":
                if "label_zh" in columns:
                    zh, en = col("label_zh"), None
                    obs = aliases.get(zh, [])
                    en = obs[0] if len(obs) == 1 else None
                    add("types", {
                        "id": en,
                        "id_status": "observed_alias_only" if en else "not_stated_in_source",
                        "label_zh": zh,
                        "question": col("question"),
                        "admission_test": col("admission_test"),
                        "source_refs": sr,
                    })
                elif "id" in columns:
                    ident = cell_field_name(col("id")) or col("id").strip()
                    add("types", {
                        "id": ident,
                        "id_status": "stated_in_source",
                        "label_zh": None,
                        "role": col("role"),
                        "directory": col("directory"),
                        "source_refs": sr,
                    })
                else:
                    label = col("label")
                    # 英文 id 优先取单元格里明确写出的反引号 token（如 `procedure`），
                    # 中文名再用同现模式找；找不到的中文名保留去掉反引号后的原文，不编造。
                    en = cell_field_name(label)
                    m = None
                    for pat in ALIAS_PATTERNS:
                        m = pat.search(label)
                        if m:
                            break
                    if m:
                        zh = m.group("zh")
                        en = en or m.group("en")
                    else:
                        zh = re.sub(r"`[^`]+`", "", label).strip(" （）()")
                    add("types", {
                        "id": en, "id_status": "stated_in_source" if en else "not_stated_in_source",
                        "label_zh": zh, "label_raw": label,
                        "registry_count": col("registry_count"),
                        "directory": col("directory"),
                        "boundary": col("boundary"),
                        "source_refs": sr,
                    })
            elif emit in ("common_fields", "conditional_fields"):
                cell = col("name") or col("label")
                name = cell_field_name(cell)
                req = req_default
                if ex.get("requirement_from") == "required_cell":
                    rc = col("required_cell")
                    req = "derived" if "派生" in rc else ("required" if "是" in rc else "optional")
                definition = col("definition")
                extra = {}
                if col("form"):
                    extra["form"] = col("form")
                if col("value"):
                    extra["value_hint"] = col("value")
                if col("required_cell"):
                    extra["required_cell_raw"] = col("required_cell")
                add(emit, make_field(name, cell, definition, req, basis, layer, sr, extra))
            elif emit == "type_specific_fields":
                if ex.get("type_from_column"):
                    tkey = cell_field_name(col("type")) or col("type").strip()
                    names = cell_all_field_names(col("fields"))
                    for nm in names:
                        add("type_fields", make_field(nm, nm, col("fields"), req_default, basis, layer, sr), tkey)
                else:
                    tkey = type_hint or "*"
                    name = cell_field_name(col("name"))
                    add("type_fields", make_field(name, col("name"), col("definition"), req_default, basis, layer, sr), tkey)
            elif emit == "content_groups":
                tkey = type_hint or "*"
                add("content_groups", {"group": col("group"), "elements": col("elements"), "source_refs": sr}, tkey)
            elif emit == "nested_fields":
                add("nested_fields", make_field(cell_field_name(col("path")), col("path"), col("definition"),
                                               "unspecified", "来源以字段路径形式给出，未规定必填性", layer, sr))
            elif emit == "relation_fields":
                add("relation_fields", make_field(cell_field_name(col("name")), col("name"), col("definition"),
                                                 "unspecified", "关系层记录列，未规定必填性", layer, sr))
            elif emit == "structure_nodes":
                add("structure_nodes", {"node_type": cell_field_name(col("node_type")) or col("node_type"),
                                        "directory": col("directory"), "role": col("role"),
                                        "judgement": col("judgement"), "source_refs": sr})
            elif emit == "deprecated_types":
                add("deprecated_types", {"old_type": col("old_type"), "new_type": col("new_type"),
                                         "migration_date": col("migration_date"), "source_refs": sr})
            elif emit == "type_field_observations":
                add("type_field_observations", {"label_zh": col("label_zh"), "field_count": col("field_count"),
                                                "core_fields": col("core_fields"), "source_refs": sr})
            elif emit == "enum_observations":
                add("enum_observations", {"entry": col("entry"), "meaning": col("meaning"),
                                          "limit": col("limit"), "source_refs": sr})

    # ---- 代码块 / 列表 / 段落 ----
    elif kind == "fenced":
        block = fenced_lines(doc, start, end)
        if emit == "content_sections":
            for i, txt in block:
                m = re.match(r"^##\s+(.+)$", txt)
                if m:
                    add("content_sections", {"section": m.group(1).strip(), "source_refs": [ref(doc, i)]})
        else:
            if block:
                add("decision_rules", {"rule_id": ex["id"], "text": "\n".join(t for _, t in block),
                                      "source_refs": [block_ref(doc, start, end)]})
    elif kind == "numbered_list":
        for i in range(start, end):
            if NUMBERED.match(lines[i]):
                if emit == "admission_questions":
                    add("admission_questions", {"text": lines[i].strip(), "source_refs": [ref(doc, i)]})
                else:
                    add("content_sections", {"section": lines[i].strip(), "source_refs": [ref(doc, i)]})
    elif kind == "paragraph":
        txt = "\n".join(lines[i].strip() for i in range(start, end) if lines[i].strip()
                        and not lines[i].strip().startswith("#"))
        if txt:
            add("decision_rules", {"rule_id": ex["id"], "text": txt, "source_refs": [block_ref(doc, start, end)]})
    elif kind == "heading_types":
        pat = re.compile(ex["heading_pattern"])
        for i in range(start, end):
            m = pat.match(lines[i].strip())
            if m:
                add("types", {"id": m.group("en"), "id_status": "stated_in_source",
                              "label_zh": m.group("zh").strip(), "source_refs": [ref(doc, i)]})
    elif kind == "yaml_keys":
        for i in range(start, end):
            line = lines[i]
            if line.strip().startswith("#") or line.strip() == "---":
                continue
            m = FIELD_KEY.match(line)
            if not m:
                continue
            name = m.group(1)
            if name in ("true", "false", "null"):
                continue
            emit_field = make_field(name, name, "", req_default, basis, layer, [ref(doc, i)],
                                    {"value_ignored": True,
                                     "value_ignored_reason": "示例中的值常为 <占位符>，不是知识；只登记字段名"})
            if "type_hint" in ex or ex.get("type_from_column"):
                add("type_fields", emit_field, type_hint or "*")
            elif emit == "common_fields":
                add("common_fields", emit_field)
            elif emit == "conditional_fields":
                add("conditional_fields", emit_field)
            else:
                add("type_fields", emit_field, type_hint or "*")
    elif kind == "bold_fields":
        for i in range(start, end):
            m = BOLD_KEY.search(lines[i])
            if m:
                add("type_fields", make_field(m.group(1), m.group(1), "", req_default, basis, layer,
                                              [ref(doc, i)]), type_hint or "*")
    elif kind == "subtype_enum":
        current = None
        for i in range(start, end):
            line = lines[i]
            h = re.match(r"^##\s+(.+)$", line.strip())
            if h:
                title = h.group(1)
                lead = re.match(r"^([A-Za-z_]{3,24})[（(]", title)  # Person（人物）
                inner = re.search(r"[（(]([A-Za-z_]{3,24})[）)]", title)  # 作品（Work）
                current = (lead.group(1) if lead else inner.group(1) if inner else None)
                current = current.lower() if current else None
            m = re.match(r"^\s*sub_type:\s*(.+)$", line)
            if m and current:
                vals = [v.strip() for v in m.group(1).split("|") if v.strip()]
                add("sub_type_enums", {"type": current, "values": vals, "source_ref": ref(doc, i)})
    else:
        system["unresolved"].append({"id": ex["id"], "reason": f"未知 kind: {kind}"})

    system["extraction_log"].append(log)


def build_system(sysdef: dict, profiles: dict, doc_cache: DocCache, aliases: dict[str, list[str]]) -> dict:
    system = empty_system(sysdef, doc_cache)
    for d in sysdef["documents"]:
        doc = doc_cache.get(d["path"])
        system["documents"].append({
            "path": doc["path"], "role": d["role"], "note": d.get("note", ""),
            "bytes": doc["bytes"], "sha256": doc["sha256"], "line_count": len(doc["lines"]),
        })
    prof = next((p for p in profiles["profiles"] if p["system_id"] == sysdef["system_id"]), None)
    if not prof:
        system["unresolved"].append({"id": "profile", "reason": "未登记适配 profile，保持空注册表"})
        return system
    for raw_ex in prof["extractions"]:
        for ex in expand(raw_ex):
            apply_ex(system, ex, doc_cache, aliases)
    return system


# --------------------------------------------------------------------------- 报告
def type_keys(system: dict, aliases: dict[str, list[str]]) -> list[str]:
    """跨体系对齐只依据文档观测到的中英同现；观测不到的保持原文，不猜。"""
    keys = []
    for t in system["types"]:
        k = t.get("id")
        if not k:
            zh = (t.get("label_zh") or t.get("label_raw") or "").strip()
            obs = aliases.get(zh, [])
            k = obs[0] if len(obs) == 1 else (zh or "?")
        keys.append(k)
    return keys


def diff_report(systems: list[dict], aliases: dict[str, list[str]]) -> str:
    out = ["# 知识元类型体系差异报告（自动生成，不裁决）", "",
           "> 由 `adapt_types.py` 从登记的真实规范文档抽取。本报告只呈现差异，",
           "> **不合并体系、不判定哪套正确、不替用户选定生效基线**。", "",
           "## 1. 已适配的体系", "",
           "| system_id | 类型数 | 公共必需字段 | 条件/可选字段 | 类型专有字段条目 | 文档数 |",
           "|---|---:|---:|---:|---:|---:|"]
    for s in systems:
        tf = sum(len(v) for v in s["type_fields"].values())
        out.append(f"| `{s['system_id']}` | {len(s['types'])} | {len(s['common_fields'])} | "
                   f"{len(s['conditional_fields'])} | {tf} | {len(s['documents'])} |")
    out += ["", "## 2. 类型集合差异", ""]
    keysets = {s["system_id"]: set(type_keys(s, aliases)) for s in systems}
    allk = sorted(set().union(*keysets.values()))
    out += ["| 类型标识 | " + " | ".join(f"`{k}`" for k in keysets) + " |", "|---|" + "---|" * len(keysets)]
    for k in allk:
        out.append(f"| `{k}` | " + " | ".join("✓" if k in v else "—" for v in keysets.values()) + " |")
    out += ["", "说明：", "",
            "- 对齐只依据 `aliases-observed.json` 中**文档明确出现的中英同现**（如「人物（person）」）；未观测到同现的中文名保持原文，绝不手工指派英文 id。",
            "- 中文名与英文 id 在同一列混用，正说明各来源写法不同；本表不把它们强行统一。",
            "- 「—」表示该体系文档未写出此类型，**不等于判定该体系不支持**，只是本次未观测到。",
            "", "## 3. 各体系的类型清单与直接出处", ""]
    for s in systems:
        out += [f"### `{s['system_id']}` — {s['label']}", ""]
        if not s["types"]:
            out.append("（未抽到类型；见 unresolved）")
        for t in s["types"]:
            label = t.get("label_zh") or t.get("label_raw") or "—"
            ident = t.get("id") or "(未写出英文 id)"
            r = t["source_refs"][0] if t.get("source_refs") else {}
            out.append(f"- `{ident}` / {label} — 出处 `{r.get('path','?')}` L{r.get('line') or r.get('line_start','?')}")
        out.append("")
    out += ["## 4. 公共字段要求差异（同名类型 / 同名不同要求）", ""]
    field_map: dict[str, dict[str, set[str]]] = {}
    for s in systems:
        for fld in s["common_fields"] + s["conditional_fields"]:
            n = fld.get("name") or fld.get("raw_label")
            if not n:
                continue
            field_map.setdefault(n, {}).setdefault(s["system_id"], set()).add(fld["requirement"])
    multi = [(n, v) for n, v in field_map.items() if len({r for rs in v.values() for r in rs}) > 1]
    if multi:
        out += ["| 字段 | 各体系标注的 requirement |", "|---|---|"]
        for n, v in sorted(multi):
            out.append(f"| `{n}` | " + "; ".join(f"`{k}`: {', '.join(sorted(rs))}" for k, rs in v.items()) + " |")
    else:
        out.append("本次未观测到同名公共字段被标成不同 requirement 的情况。")
    out += ["", "## 5. 未裁决事项（留给第四步边界审查）", "",
            "1. 生效基线未选定：`active-types.json` 的 `active_system_id` 为 `null`，需用户确认后才写死。",
            "2. 结构节点不是知识元：`structure_nodes` 单列，不得并入类型集。",
            "3. 废弃类型与类型演化：`deprecated_types` 只记录文档写出的映射，不据此改动任何体系。",
            "4. 同一中文名在不同体系可能指不同对象范围（如 place 是否含建筑、institution 是否含政治实体），本步不裁决。",
            ""]
    return "\n".join(out)


def human_table(systems: list[dict]) -> str:
    out = ["# 知识元类型 · 内容与字段总表（自动生成）", "",
           "> 每一行都来自真实规范文档；`L` 为源文件行号，可用它回查逐字原文。",
           "> 本表是**类型定义**，不是具体知识元；本步不生成任何一张卡。", ""]
    for s in systems:
        out += [f"## `{s['system_id']}` — {s['label']}", "", f"来源：{s['origin']}", ""]
        out += ["### 类型", "", "| type id | 中文名 | 判定/角色 | 出处 |", "|---|---|---|---|"]
        for t in s["types"]:
            r = t["source_refs"][0] if t.get("source_refs") else {}
            loc = f"`{r.get('path','')}` L{r.get('line') or r.get('line_start','')}"
            desc = t.get("admission_test") or t.get("boundary") or t.get("role") or t.get("question") or "—"
            out.append(f"| `{t.get('id') or '—'}` | {t.get('label_zh') or '—'} | {desc} | {loc} |")
        out += ["", "### 公共字段（元数据层）", "", "| 字段 | requirement | 含义 | 出处 |", "|---|---|---|---|"]
        for f in s["common_fields"] + s["conditional_fields"]:
            r = f["source_refs"][0]
            d = (f.get("definition") or "").replace("|", "／").replace("\n", " ")
            out.append(f"| `{f.get('name') or f.get('raw_label')}` | {f['requirement']} | {d[:110]} | "
                       f"`{r['path']}` L{r.get('line') or r.get('line_start')} |")
        if s["type_fields"]:
            out += ["", "### 类型专有内容字段", ""]
            for tkey, fields in sorted(s["type_fields"].items()):
                names = [f.get("name") or f.get("raw_label") for f in fields]
                out.append(f"- **`{tkey}`**（{len(fields)} 条）：" + "、".join(f"`{n}`" for n in names if n))
                for f in fields:
                    r = f["source_refs"][0]
                    d = (f.get("definition") or "").replace("|", "／").replace("\n", " ")
                    if d:
                        out.append(f"    - `{f.get('name') or f.get('raw_label')}`：{d[:120]}  "
                                   f"— `{r['path']}` L{r.get('line') or r.get('line_start')}")
        if s["content_groups"]:
            out += ["", "### 内容维度分组（中文原文，未拆成机器字段名）", ""]
            for tkey, groups in sorted(s["content_groups"].items()):
                out.append(f"- **`{tkey}`**：" + "；".join(f"{g['group']}" for g in groups))
        if s["content_sections"]:
            out += ["", "### 正文节结构", "", "| 节 | 出处 |", "|---|---|"]
            for c in s["content_sections"]:
                r = c["source_refs"][0]
                out.append(f"| {c['section'].replace('|','／')} | `{r['path']}` L{r.get('line') or r.get('line_start')} |")
        out.append("")
    return "\n".join(out)


def adaptation_log(systems: list[dict], alias_pairs: list[dict]) -> str:
    out = ["# 第一步适配运行日志", "", f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
           f"- 适配体系数：{len(systems)}", f"- 观测到的中英同现条数：{len(alias_pairs)}", "",
           "## 每个体系的抽取明细", ""]
    for s in systems:
        out += [f"### `{s['system_id']}`", "", "| 抽取项 | kind → emit | 命中行区间 | 产出条数 | 状态 |",
                "|---|---|---|---:|---|"]
        for l in s["extraction_log"]:
            span = f"L{l['span'][0]}–L{l['span'][1]}" if l.get("span") else "—"
            out.append(f"| `{l['id']}` | {l['kind']} → {l['emit']} | {span} | {l['items']} | "
                       f"{'未命中' if l.get('error') else 'OK'} |")
        out.append("")
        if s["unresolved"]:
            out.append("**未决项**：")
            for u in s["unresolved"]:
                out.append(f"- `{u['id']}`：{u['reason']}")
            out.append("")
    out += ["## 边界声明", "",
            "- 本日志只统计机械抽取结果；「产出条数」不等于「语义正确」，也不等于「字段必填」。",
            "- 未读取任何设计史章节 PDF；未生成任何具体知识元。",
            "- 未替用户选定生效类型体系。", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- 主流程
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="只统计，不写文件")
    args = ap.parse_args()

    doc_cache = DocCache(ROOT)
    alias_pairs, aliases = observe_aliases(doc_cache)
    systems = [build_system(sd, PROFILE_SET, doc_cache, aliases) for sd in SOURCE_REGISTRY["systems"]]

    print("=== 知识元类型适配（第一步） ===")
    for s in systems:
        tf = sum(len(v) for v in s["type_fields"].values())
        print(f"  {s['system_id']:<12} 类型 {len(s['types']):>2} | 公共字段 {len(s['common_fields']):>2} | "
              f"条件字段 {len(s['conditional_fields']):>2} | 专有字段 {tf:>3} | "
              f"未决 {len(s['unresolved'])}")
    print(f"  观测到的中英同现：{len(alias_pairs)} 条")
    if args.dry_run:
        print("  --dry-run：未写文件")
        return 0

    REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for s in systems:
        s["generated_at"] = stamp
        s["generator"] = "my-agent/01-types/scripts/adapt_types.py"
        s["discipline"] = {
            "source_only": True,
            "no_fabrication": "每条类型/字段均带 source_refs；未观测到的英文 id 保持 null；不补字段、不合并体系",
            "not_a_knowledge_unit": "本注册表是类型定义，不含任何具体知识元",
        }
        (REGISTRY_DIR / f"{s['system_id']}.json").write_text(
            json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (REGISTRY_DIR / "aliases-observed.json").write_text(json.dumps({
        "note": "仅从登记文档中的中英同现抽取，用于跨体系对齐；不是人工映射表，不构成对新类型 id 的推断。",
        "pair_count": len(alias_pairs),
        "zh_to_en": aliases,
        "pairs": alias_pairs,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    active_path = REGISTRY_DIR / "active-types.json"
    if active_path.exists():
        active = json.loads(active_path.read_text(encoding="utf-8"))
        active["candidate_systems"] = [s["system_id"] for s in systems]
        if active.get("active_system_id") is not None:
            active["note"] = "已由用户选定生效基线；脚本重跑时保留该选择，不覆盖、不自动合并体系。"
            active["status"] = "SELECTED"
        else:
            active["note"] = ("未替用户选定基线。四套体系的差异见 DIFF-REPORT.md；"
                              "确认后把 active_system_id 改为其中之一，第二步才启动。")
            active["status"] = "UNSELECTED"
            active["selected_by"] = None
            active["selected_at"] = None
    else:
        active = {
            "active_system_id": None,
            "status": "UNSELECTED",
            "candidate_systems": [s["system_id"] for s in systems],
            "note": "未替用户选定基线。四套体系的差异见 DIFF-REPORT.md；确认后把 active_system_id 改为其中之一，第二步才启动。",
            "selected_by": None,
            "selected_at": None,
        }
    active["last_adapted_at"] = stamp
    active_path.write_text(json.dumps(active, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (REGISTRY_DIR / "DIFF-REPORT.md").write_text(diff_report(systems, aliases) + "\n", encoding="utf-8")
    (REGISTRY_DIR / "TYPE-FIELD-TABLE.md").write_text(human_table(systems) + "\n", encoding="utf-8")
    (REPORTS_DIR / "adaptation-log.md").write_text(adaptation_log(systems, alias_pairs) + "\n", encoding="utf-8")
    (REPORTS_DIR / "extraction-stats.json").write_text(json.dumps({
        "generated_at": stamp,
        "systems": [{
            "system_id": s["system_id"], "types": len(s["types"]),
            "common_fields": len(s["common_fields"]), "conditional_fields": len(s["conditional_fields"]),
            "type_specific_fields": sum(len(v) for v in s["type_fields"].values()),
            "content_groups": sum(len(v) for v in s["content_groups"].values()),
            "unresolved": len(s["unresolved"]),
        } for s in systems],
        "alias_pairs": len(alias_pairs),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"  已写入：{REGISTRY_DIR} 与 {REPORTS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
