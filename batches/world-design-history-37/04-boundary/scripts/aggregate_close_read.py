#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""第四步·把逐小节精读结果汇总成边界审查 / 门槛核算 / 缺口池 / 发现状态 / 覆盖台账。

只做计数与归并，不做语义裁决：
  - 类型覆盖：15 类里哪些真被用到、哪些只用了一次、哪些 pending 最多；
  - 谓词覆盖：67 条正式谓词用了哪些、哪些缺口反复出现；
  - 门槛：新类型 / 字段 / 谓词 / 20 KU / 图示资产 五类计数，达到门槛只记 reassessment_only；
  - 缺口池：按 kind 归并，进池不删除，附样例证据；
  - 图谱就绪：有节点、有边、但没有 Topic 归属 → 只能是 KU 关系图，不是五层结构图。

确定性：JSON 不写时间戳（时间只写 .md），避免被下游锚定后漂移。

用法：
  python -B -X utf8 04-boundary/scripts/aggregate_close_read.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
CR = REPO / "04-boundary" / "close-reading"
EX = CR / "extracts"
REG = REPO / "01-types" / "registry" / "kds-15.json"
REL = (
    REPO.parent
    / "COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml"
)
OUT = REPO / "04-boundary"


def load_types() -> list[dict]:
    d = json.loads(REG.read_text(encoding="utf-8"))
    return d["types"]


def load_predicates() -> set[str]:
    import re

    s = REL.read_text(encoding="utf-8")
    body = s.split("legacy_generic_types:", 1)[0]
    return set(re.findall(r"^\s*-\s+([a-z_]+)\s*$", body, re.M))


def main() -> int:
    types = load_types()
    preds = load_predicates()
    files = sorted(EX.glob("ch*.json"))
    if not files:
        print("[FAIL] 没有精读卡")
        return 2
    # 只统计「逐章校验 PASS」的章；未通过或半成品不进台账，避免把半张卡当已完成
    status_map = {}
    st_file = CR / "status.json"
    if st_file.is_file():
        status_map = json.loads(st_file.read_text(encoding="utf-8"))
    pending = [f.stem for f in files if status_map.get(f.stem, {}).get("status") != "PASS"]
    files = [f for f in files if status_map.get(f.stem, {}).get("status") == "PASS"]
    if not files:
        print("[FAIL] 没有任何一章通过校验")
        return 2

    per_ch: list[dict] = []
    type_units: dict[str, list[dict]] = defaultdict(list)
    type_pending: Counter = Counter()
    pred_use: Counter = Counter()
    pred_by_ch: dict[str, set[str]] = defaultdict(set)
    gaps: dict[str, list[dict]] = defaultdict(list)
    notes_all: list[dict] = []
    ku_n = 0
    rel_n = 0
    fig_n = 0
    fig_with_asset = 0
    decisions = Counter()
    chapter_units: dict[str, list[dict]] = {}

    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        ch = d["chapter"]
        ch_u = 0
        ch_r = 0
        ch_f = 0
        ch_n = 0
        for s in d["sections"]:
            for u in s.get("units") or []:
                ch_u += 1
                decisions[u["decision"]] += 1
                type_units[u["type"]].append(
                    {
                        "uid": u["uid"],
                        "name": u["name"],
                        "chapter": ch,
                        "section": s["sid"],
                        "decision": u["decision"],
                    }
                )
                if u["decision"] == "pending":
                    type_pending[u["type"]] += 1
            for r in s.get("relations") or []:
                ch_r += 1
                if r.get("predicate"):
                    pred_use[r["predicate"]] += 1
                    pred_by_ch[r["predicate"]].add(ch)
                else:
                    gaps["relation_predicate_gap"].append(
                        {
                            "chapter": ch,
                            "section": s["sid"],
                            "rid": r.get("rid"),
                            "note": r.get("predicate_gap_note", ""),
                        }
                    )
            for g in s.get("figures") or []:
                ch_f += 1
                if g.get("image"):
                    fig_with_asset += 1
            for nb in s.get("boundary_notes") or []:
                ch_n += 1
                rec = {
                    "kind": nb.get("kind"),
                    "chapter": ch,
                    "section": s["sid"],
                    "title": s.get("title"),
                    "note": nb.get("note", ""),
                    "evidence": nb.get("evidence") or [],
                }
                gaps[nb.get("kind") or "unclassified"].append(rec)
                notes_all.append(rec)
        ku_n += ch_u
        rel_n += ch_r
        fig_n += ch_f
        per_ch.append(
            {
                "chapter": ch,
                "label": d.get("label"),
                "sections": len(d["sections"]),
                "units": ch_u,
                "relations": ch_r,
                "figures": ch_f,
                "boundary_notes": ch_n,
            }
        )
        chapter_units[ch] = [
            u for v in type_units.values() for u in v if u["chapter"] == ch
        ]

    # ---- 类型边界 ----
    type_rows = []
    for t in types:
        label = t["label_zh"]
        us = type_units.get(label, [])
        type_rows.append(
            {
                "type": label,
                "type_id": t["id"],
                "id_status": t["id_status"],
                "admission_test": t["admission_test"],
                "used": len(us),
                "pending": type_pending.get(label, 0),
                "chapters": sorted({u["chapter"] for u in us}),
                "samples": [u["name"] for u in us[:8]],
            }
        )
    unused = [r["type"] for r in type_rows if r["used"] == 0]
    observed = {r["type"] for r in type_rows if r["used"] > 0}

    # ---- 谓词缺口归并 ----
    gap_notes: dict[str, dict] = {}
    for g in gaps.get("relation_predicate_gap", []):
        key = (g.get("note") or "").strip()
        if not key:
            continue
        e = gap_notes.setdefault(key, {"note": key, "count": 0, "chapters": set(), "samples": []})
        e["count"] += 1
        e["chapters"].add(g["chapter"])
        if len(e["samples"]) < 3:
            e["samples"].append({"chapter": g["chapter"], "section": g["section"], "rid": g.get("rid")})
    for v in gap_notes.values():
        v["chapters"] = sorted(v["chapters"])

    # ---- 缺口池 ----
    pool = []
    for kind, items in sorted(gaps.items(), key=lambda kv: -len(kv[1])):
        pool.append(
            {
                "kind": kind,
                "count": len(items),
                "chapters": sorted({i["chapter"] for i in items}),
                "status": "in_pool",
                "lifecycle": "in_pool → dormant → revived；不删除",
                "samples": [
                    {
                        "chapter": i["chapter"],
                        "section": i["section"],
                        "title": i.get("title"),
                        "note": i["note"],
                        "evidence": i.get("evidence", [])[:2],
                    }
                    for i in items[:5]
                ],
            }
        )

    # ---- 门槛核算 ----
    type_gap_notes = [i for i in gaps.get("type_gap", [])]
    field_gap_notes = [i for i in gaps.get("field_gap", [])]
    threshold = {
        "new_type": {
            "candidates": len(type_gap_notes),
            "distinct_notes": len({i["note"] for i in type_gap_notes}),
            "rule": "新类型先入 Other 池，攒够同类再涌现，不得为单个案例新增",
            "gate_20": len(type_gap_notes) >= 20,
            "status": "reassessment_only" if len(type_gap_notes) >= 20 else "insufficient",
            "promoted": 0,
        },
        "new_field": {
            "candidates": len(field_gap_notes),
            "distinct_notes": len({i["note"] for i in field_gap_notes}),
            "rule": "字段缺口攒够 ≥5 个对象再转正",
            "gate_5": len({i["note"] for i in field_gap_notes}) >= 5,
            "status": "reassessment_only"
            if len({i["note"] for i in field_gap_notes}) >= 5
            else "insufficient",
            "promoted": 0,
        },
        "new_predicate": {
            "candidates": len(gaps.get("relation_predicate_gap", [])),
            "distinct_notes": len(gap_notes),
            "rule": "谓词缺口攒够 ≥5 条或跨 3 来源再评估",
            "gate_5": len(gaps.get("relation_predicate_gap", [])) >= 5,
            "distinct_chapters": len({g["chapter"] for g in gaps.get("relation_predicate_gap", [])}),
            "gate_3_sources": len({g["chapter"] for g in gaps.get("relation_predicate_gap", [])}) >= 3,
            "status": "reassessment_only" if len(gap_notes) >= 5 else "insufficient",
            "promoted": 0,
        },
        "ku_20_batch": {
            "ku_total": ku_n,
            "rule": "新增/修改 KU 攒够 20 个，Agent 触发一次增量发现",
            "triggered": False,
            "reason": "数量已远超 20，但手册 P7 / 副本 evolve-hierarchy 要求纯语义推理、禁止数量阈值自动晋升；本步不因计数自动生成 Topic/Theme/Dimension/Domain。",
        },
        "figure_asset": {
            "figures": fig_n,
            "with_image": fig_with_asset,
            "rule": "示例图是资产问题，不是类型问题",
            "status": "ok" if fig_n == fig_with_asset else "partially_missing",
        },
    }

    # ---- 图谱就绪 ----
    graph = {
        "nodes_typed": ku_n,
        "edges_with_predicate": sum(pred_use.values()),
        "edges_without_predicate": len(gaps.get("relation_predicate_gap", [])),
        "topic_membership": 0,
        "theme_dimension_domain": 0,
        "readiness": "LIMITED_KU_RELATION_GRAPH",
        "reason": "有类型化节点与带谓词的边，但没有 Topic membership 与层级节点；按副本 knowledge-graph 规定，缺层级的 KU 只能显示「待组织」，不得为布局推断归属。",
        "can_export": False,
    }

    coverage = {
        "source": "04-boundary/close-reading/extracts/*.json（仅计逐章校验 PASS 的章）",
        "chapters_pending_validation": sorted(pending),
        "chapters_read": len(per_ch),
        "sections_read": sum(p["sections"] for p in per_ch),
        "per_chapter": per_ch,
        "totals": {
            "units": ku_n,
            "admit": decisions.get("admit", 0),
            "pending": decisions.get("pending", 0),
            "reject": decisions.get("reject", 0),
            "relations": rel_n,
            "relations_with_predicate": sum(pred_use.values()),
            "relations_predicate_gap": len(gaps.get("relation_predicate_gap", [])),
            "figures": fig_n,
            "boundary_notes": len(notes_all),
        },
    }

    review = {
        "types_registered": len(types),
        "types_observed": len(observed),
        "types_unused": unused,
        "rows": type_rows,
        "note": "未使用 ≠ 应删除（进池不删除）；pending 最多的类型是边界最模糊的类型。",
    }

    (OUT / "chapters").mkdir(parents=True, exist_ok=True)
    (OUT / "reviews").mkdir(parents=True, exist_ok=True)
    (OUT / "pools").mkdir(parents=True, exist_ok=True)
    (OUT / "discovery").mkdir(parents=True, exist_ok=True)

    write = lambda p, o: (OUT / p).write_text(
        json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    write("chapters/CHAPTER-COVERAGE-CLOSE.json", coverage)
    write("reviews/TYPE-BOUNDARY-REVIEW-CLOSE.json", review)
    write("reviews/THRESHOLD-AUDIT-CLOSE.json", threshold)
    write("pools/BOUNDARY-POOLS-CLOSE.json", pool)
    write("discovery/DISCOVERY-STATE-CLOSE.json", graph)
    write(
        "reviews/PREDICATE-USAGE.json",
        {
            "canonical_total": len(preds),
            "used": len(pred_use),
            "unused": sorted(preds - set(pred_use)),
            "counts": dict(sorted(pred_use.items(), key=lambda kv: -kv[1])),
            "gap_notes": sorted(gap_notes.values(), key=lambda v: -v["count"]),
        },
    )

    print(
        f"[OK] 章 {len(per_ch)} · 小节 {coverage['sections_read']} · "
        f"知识元 {ku_n}（admit {decisions.get('admit',0)} / pending {decisions.get('pending',0)} / reject {decisions.get('reject',0)}）· "
        f"关系 {rel_n}（带谓词 {sum(pred_use.values())} / 缺口 {len(gaps.get('relation_predicate_gap',[]))}）· "
        f"图 {fig_n} · 疑点 {len(notes_all)} · 用到类型 {len(observed)}/15 · 用到谓词 {len(pred_use)}/{len(preds)}"
    )
    print("  类型未用：" + ("、".join(unused) if unused else "无"))
    top_pending = type_pending.most_common(5)
    if top_pending:
        print("  pending 最多：" + "，".join(f"{k}{v}" for k, v in top_pending))
    print("  缺口池前 5：" + "，".join(f"{p['kind']}{p['count']}" for p in pool[:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
