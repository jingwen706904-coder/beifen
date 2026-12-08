#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent / 第一步：类型注册表校验器（只读，不修改注册表）。

机械检查「不编造」这条铁律：
  1. 每条类型/字段/规则都必须带 source_ref(s)；
  2. 每条引用的 path + 行号 + quote 必须能在当前磁盘文件上逐字复现；
  3. 源文件 sha256 必须与适配时一致（来源漂移即报错，不静默沿用旧结果）；
  4. 字段名里不得出现 <占位符> / TODO / 待补 等未定内容；
  5. requirement 必须在受控枚举内；
  6. 结构节点、废弃类型必须与知识元类型分开存放。

注意：本校验只证明「可追溯 + 格式合法」，**不证明语义正确**。
用法：python -X utf8 validate_types.py   （退出码 0=机械通过，1=有错误）
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE = Path(__file__).resolve().parents[2]
TYPES_DIR = BASE / "01-types"
REGISTRY_DIR = TYPES_DIR / "registry"
REPORTS_DIR = TYPES_DIR / "reports"
ROOT = (BASE / json.loads((TYPES_DIR / "source-registry.json").read_text(encoding="utf-8"))["knowledge_base_root"]).resolve()
PROFILE_SET = json.loads((TYPES_DIR / "adapt-profiles.json").read_text(encoding="utf-8"))
REQUIREMENTS = set(PROFILE_SET["requirements_enum"])

PLACEHOLDER = re.compile(r"<[^>]*>|\bTODO\b|待补|待定|暂无|None|N/A|XXX")

errors: list[dict] = []
warnings: list[dict] = []
checked_refs = 0
checked_items = 0
file_cache: dict[str, list[str]] = {}
sha_cache: dict[str, str] = {}


def err(where: str, msg: str):
    errors.append({"where": where, "message": msg})


def warn(where: str, msg: str):
    warnings.append({"where": where, "message": msg})


def lines_of(path: str) -> list[str] | None:
    if path not in file_cache:
        p = ROOT / path
        if not p.is_file():
            err(path, "引用的源文件已不存在")
            return None
        raw = p.read_bytes()
        sha_cache[path] = hashlib.sha256(raw).hexdigest()
        file_cache[path] = raw.decode("utf-8").splitlines()
    return file_cache[path]


def check_ref(where: str, r: dict):
    global checked_refs
    checked_refs += 1
    if not isinstance(r, dict) or not r.get("path") or not r.get("quote"):
        err(where, "source_ref 缺少 path 或 quote")
        return
    lines = lines_of(r["path"])
    if lines is None:
        return
    if "line" in r:
        n = r["line"]
        if not (1 <= n <= len(lines)):
            err(where, f"行号越界 L{n}（文件共 {len(lines)} 行）")
            return
        actual = lines[n - 1].strip()
        if actual != r["quote"].strip():
            err(where, f"L{n} 原文不复现：引用={r['quote']!r} 实际={actual!r}")
    elif "line_start" in r and "line_end" in r:
        a, b = r["line_start"], r["line_end"]
        if not (1 <= a <= b <= len(lines)):
            err(where, f"行段越界 L{a}–L{b}")
            return
        actual = "\n".join(lines[a - 1:b]).strip()
        if actual != r["quote"].strip():
            err(where, f"L{a}–L{b} 原文块不复现（内容或行号已漂移）")
    else:
        err(where, "source_ref 缺少 line 或 line_start/line_end")
    if r.get("sha256") and r["sha256"] != sha_cache.get(r["path"]):
        err(where, "源文件 sha256 与适配时不一致（来源已变更，需重跑适配）")


def check_item(where: str, item: dict, *, check_placeholder: bool = True):
    global checked_items
    checked_items += 1
    if not isinstance(item, dict):
        err(where, "条目不是对象")
        return
    rs = item.get("source_refs") or ([item["source_ref"]] if item.get("source_ref") else [])
    if not rs:
        err(where, "条目缺少 source_refs（无出处即视为编造）")
        return
    for r in rs:
        check_ref(where, r)
    if "requirement" in item and item["requirement"] not in REQUIREMENTS:
        err(where, f"requirement 非法：{item['requirement']}")
    if check_placeholder:
        for key in ("name", "raw_label", "group", "section"):
            v = item.get(key)
            if isinstance(v, str) and PLACEHOLDER.search(v):
                err(where, f"字段 {key} 含占位符/未定内容：{v!r}")
        for v in item.get("values", []) or []:
            if isinstance(v, str) and PLACEHOLDER.search(v):
                err(where, f"枚举值含占位符：{v!r}")


def main() -> int:
    registry_files = sorted(p for p in REGISTRY_DIR.glob("*.json")
                            if p.name not in ("aliases-observed.json", "active-types.json"))
    if not registry_files:
        print("[FAIL] 没有找到注册表，请先运行 adapt_types.py")
        return 1

    summary = []
    for p in registry_files:
        data = json.loads(p.read_text(encoding="utf-8"))
        sid = data.get("system_id", p.stem)
        where0 = f"{p.name}"

        for d in data.get("documents", []):
            if not d.get("sha256") or not d.get("bytes"):
                err(f"{where0}/documents", f"来源登记缺少哈希或字节数：{d.get('path')}")
            lines = lines_of(d["path"])
            if lines and sha_cache.get(d["path"]) != d.get("sha256"):
                err(f"{where0}/documents", f"来源文件已变更，需重跑适配：{d['path']}")

        for t in data.get("types", []):
            check_item(f"{where0}/types/{t.get('id') or t.get('label_zh')}", t)
            if t.get("id_status") not in ("stated_in_source", "observed_alias_only", "not_stated_in_source"):
                err(f"{where0}/types", f"非法 id_status：{t.get('id_status')}")
        for key in ("structure_nodes", "deprecated_types", "common_fields", "conditional_fields",
                    "relation_fields", "nested_fields", "content_sections", "admission_questions",
                    "decision_rules", "type_field_observations", "enum_observations", "sub_type_enums"):
            for item in data.get(key, []):
                check_item(f"{where0}/{key}", item)
        for tkey, items in data.get("type_fields", {}).items():
            for item in items:
                check_item(f"{where0}/type_fields/{tkey}", item)
        for tkey, items in data.get("content_groups", {}).items():
            for item in items:
                check_item(f"{where0}/content_groups/{tkey}", item)

        # 结构节点不得混进知识元类型
        type_ids = {t.get("id") for t in data.get("types", []) if t.get("id")}
        node_ids = {n.get("node_type") for n in data.get("structure_nodes", []) if n.get("node_type")}
        overlap = type_ids & node_ids
        if overlap:
            err(f"{where0}", f"structure node 混入知识元类型：{sorted(overlap)}")

        # 未决项如实报告，不算机械错误
        for u in data.get("unresolved", []):
            warn(f"{where0}/unresolved", f"{u.get('id')}: {u.get('reason')}")

        summary.append({
            "system_id": sid,
            "types": len(data.get("types", [])),
            "fields": (len(data.get("common_fields", [])) + len(data.get("conditional_fields", []))
                       + sum(len(v) for v in data.get("type_fields", {}).values())),
            "documents": len(data.get("documents", [])),
            "unresolved": len(data.get("unresolved", [])),
        })

    # aliases 也必须可追溯
    alias_path = REGISTRY_DIR / "aliases-observed.json"
    if alias_path.exists():
        aliases = json.loads(alias_path.read_text(encoding="utf-8"))
        for pair in aliases.get("pairs", []):
            check_ref("aliases-observed.json/pairs", pair.get("source_ref"))
            if not pair.get("zh") or not pair.get("en"):
                err("aliases-observed.json/pairs", "别名对缺少 zh 或 en")

    active = json.loads((REGISTRY_DIR / "active-types.json").read_text(encoding="utf-8"))
    if active.get("active_system_id") is not None:
        known = {s["system_id"] for s in summary}
        if active["active_system_id"] not in known:
            err("active-types.json", f"生效体系未在注册表中：{active['active_system_id']}")
    else:
        warn("active-types.json", "生效基线尚未选定（UNSELECTED）。这是待用户确认项，不是机械错误。")

    result = {
        "result": "PASS" if not errors else "FAIL",
        "scope": "只校验可追溯性与格式合法性；不证明语义正确、不证明字段必填、不证明类型划分合理",
        "checked_items": checked_items,
        "checked_refs": checked_refs,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "systems": summary,
        "errors": errors,
        "warnings": warnings,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = ["# 类型注册表校验报告", "",
          f"结论：**{result['result']}**｜检查条目 {checked_items}｜溯源引用 {checked_refs}｜"
          f"错误 {len(errors)}｜提示 {len(warnings)}", "",
          "> 机械通过只表示「每条都有可复现的原文出处、格式合法」，",
          "> 不表示语义正确，也不表示这些字段都必填。", "",
          "## 各体系概览", "", "| system_id | 类型 | 字段条目 | 来源文档 | 未决项 |", "|---|---:|---:|---:|---:|"]
    for s in summary:
        md.append(f"| `{s['system_id']}` | {s['types']} | {s['fields']} | {s['documents']} | {s['unresolved']} |")
    md += ["", "## 错误", ""]
    md += [f"- `{e['where']}`：{e['message']}" for e in errors] or ["（无）"]
    md += ["", "## 提示", ""]
    md += [f"- `{w['where']}`：{w['message']}" for w in warnings] or ["（无）"]
    md += ["", "## 边界", "", "- 本校验不读取设计史章节 PDF，不校验任何具体知识元。",
           "- 未命中的抽取项记在 `adaptation-log.md` 的未决项，不用猜测补齐。", ""]
    (REPORTS_DIR / "validation.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[{'PASS' if not errors else 'FAIL'}] 条目 {checked_items} | 溯源 {checked_refs} | "
          f"错误 {len(errors)} | 提示 {len(warnings)}")
    for e in errors[:12]:
        print(f"  ERROR {e['where']}: {e['message']}")
    if len(errors) > 12:
        print(f"  ... 另有 {len(errors) - 12} 条，详见 reports/validation.json")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
