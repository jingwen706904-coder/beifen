#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把第四步精读汇总的 JSON 渲染成人读的 .md（时间只写这里，不写 JSON）。"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
OUT = REPO / "04-boundary"


def load(p: str) -> dict | list:
    f = OUT / p
    if not f.is_file():
        print(f"[FAIL] 缺 {p}，先跑 aggregate_close_read.py")
        sys.exit(2)
    return json.loads(f.read_text(encoding="utf-8"))


def main() -> int:
    cov = load("chapters/CHAPTER-COVERAGE-CLOSE.json")
    rev = load("reviews/TYPE-BOUNDARY-REVIEW-CLOSE.json")
    thr = load("reviews/THRESHOLD-AUDIT-CLOSE.json")
    pool = load("pools/BOUNDARY-POOLS-CLOSE.json")
    disc = load("discovery/DISCOVERY-STATE-CLOSE.json")
    pred = load("reviews/PREDICATE-USAGE.json")
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    t = cov["totals"]

    # 覆盖台账
    lines = [
        "# 章 → 节 → 小节 精读覆盖台账（真实书）",
        "",
        f"生成时间：{ts}　｜　数据源：`04-boundary/close-reading/extracts/*.json`（逐小节精读卡）",
        "",
        f"**已精读 {cov['chapters_read']} 章 / {cov['sections_read']} 个小节**："
        f"知识元 {t['units']}（admit {t['admit']} / pending {t['pending']} / reject {t['reject']}）、"
        f"关系 {t['relations']}（带谓词 {t['relations_with_predicate']} / 谓词缺口 {t['relations_predicate_gap']}）、"
        f"图 {t['figures']}、边界疑点 {t['boundary_notes']}。",
        "",
        "> 口径：一个小节一张卡；小节＝`full.md` 里的 `## ` 标题（参考文献区不计）。"
        "每个知识元都带行号与逐字引文，校验器逐条回磁盘复现。",
        "",
        "| 章 | 小节数 | 知识元 | 关系 | 图 | 疑点 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for p in cov["per_chapter"]:
        lines.append(
            f"| {p['chapter']} {p['label']} | {p['sections']} | {p['units']} | "
            f"{p['relations']} | {p['figures']} | {p['boundary_notes']} |"
        )
    (OUT / "chapters" / "CHAPTER-COVERAGE-CLOSE.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    # 类型边界
    md = [
        "# 类型边界审查（逐小节精读实测）",
        "",
        f"生成时间：{ts}",
        "",
        f"注册 {rev['types_registered']} 类，实际用到 **{rev['types_observed']} 类**；"
        f"未使用：{'、'.join(rev['types_unused']) or '无'}。",
        "",
        "未使用 ≠ 应删除（P8 进池、不删除、可复活）。",
        "",
        "| 类型 | type_id | id 来源 | 用量 | pending | 出现章 | 样例 |",
        "|---|---|---|---:|---:|---|---|",
    ]
    for r in rev["rows"]:
        md.append(
            f"| {r['type']} | `{r['type_id']}` | {r['id_status']} | {r['used']} | "
            f"{r['pending']} | {len(r['chapters'])} | {'；'.join(r['samples'][:4])} |"
        )
    md += ["", "## 判定问（逐字取自第一步注册表，不另行编写）", ""]
    for r in rev["rows"]:
        md.append(f"- **{r['type']}**：{r['admission_test']}")
    (OUT / "reviews" / "TYPE-BOUNDARY-REVIEW-CLOSE.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8"
    )

    # 门槛核算
    md = [
        "# 门槛核算（精读实测）",
        "",
        f"生成时间：{ts}",
        "",
        "> 达到计数只表示「可进入再评估」，**不等于转正、不等于可实施**（手册 L537、副本 evolve-hierarchy L26）。"
        "本步 promoted 一律为 0。",
        "",
        "| 门槛 | 候选数 | 门槛判定 | 结论 | 转正 |",
        "|---|---:|---|---|---:|",
    ]
    nt, nf, npd = thr["new_type"], thr["new_field"], thr["new_predicate"]
    md.append(
        f"| 新类型 | {nt['candidates']}（{nt['distinct_notes']} 类缺口） | ≥20 攒批 | {nt['status']} | {nt['promoted']} |"
    )
    md.append(
        f"| 新字段 | {nf['candidates']}（{nf['distinct_notes']} 类缺口） | ≥5 对象 | {nf['status']} | {nf['promoted']} |"
    )
    md.append(
        f"| 新谓词 | {npd['candidates']} 条（{npd['distinct_notes']} 类缺口，跨 {npd['distinct_chapters']} 章） | ≥5 条或跨 3 来源 | {npd['status']} | {npd['promoted']} |"
    )
    md += [
        f"| 20 KU 攒批 | {thr['ku_20_batch']['ku_total']} | 已达数量 | 未触发 | 0 |",
        f"| 示例图资产 | {thr['figure_asset']['figures']}（有图 {thr['figure_asset']['with_image']}） | — | {thr['figure_asset']['status']} | — |",
        "",
        f"**20 KU 为什么不触发**：{thr['ku_20_batch']['reason']}",
        "",
        "## 缺口清单（进入池，不删除）",
        "",
        "见 `pools/BOUNDARY-POOLS-CLOSE.md`。",
    ]
    (OUT / "reviews" / "THRESHOLD-AUDIT-CLOSE.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8"
    )

    # 缺口池
    md = [
        "# 边界缺口池（精读实测）",
        "",
        f"生成时间：{ts}",
        "",
        "生命周期：`in_pool → dormant → revived`，**不删除**；superseded 是替代而非抹除。",
        "",
        "| kind | 条数 | 涉及章 | 状态 |",
        "|---|---:|---|---|",
    ]
    for p in pool:
        md.append(f"| {p['kind']} | {p['count']} | {len(p['chapters'])} | {p['status']} |")
    md += ["", "## 逐类样例（每类最多 5 条）", ""]
    for p in pool:
        md.append(f"### {p['kind']}（{p['count']}）")
        md.append("")
        for s in p["samples"]:
            md.append(f"- `{s['section']}`（{s['title']}）：{s['note']}")
            for e in s["evidence"]:
                md.append(f"  - L{e['line']}「{e['quote']}」")
        md.append("")
    (OUT / "pools" / "BOUNDARY-POOLS-CLOSE.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8"
    )

    # 发现状态
    md = [
        "# 发现状态与知识图谱就绪度（精读实测）",
        "",
        f"生成时间：{ts}",
        "",
        "| 项 | 值 |",
        "|---|---:|",
        f"| 类型化节点（KU） | {disc['nodes_typed']} |",
        f"| 带谓词的边 | {disc['edges_with_predicate']} |",
        f"| 无谓词的边（缺口） | {disc['edges_without_predicate']} |",
        f"| Topic membership | {disc['topic_membership']} |",
        f"| Theme / Dimension / Domain | {disc['theme_dimension_domain']} |",
        f"| 就绪度 | `{disc['readiness']}` |",
        f"| 可导出 graph.html | {disc['can_export']} |",
        "",
        f"**原因**：{disc['reason']}",
        "",
        "## 谓词使用",
        "",
        f"正式谓词 {pred['canonical_total']} 条，用到 {pred['used']} 条。",
        "",
        "| 谓词 | 次数 |",
        "|---|---:|",
    ]
    for k, v in pred["counts"].items():
        md.append(f"| `{k}` | {v} |")
    if pred["gap_notes"]:
        md += ["", "## 谓词缺口（同一条缺口合并计数）", ""]
        for g in pred["gap_notes"]:
            md.append(f"- **{g['count']} 次**（{len(g['chapters'])} 章）：{g['note']}")
    (OUT / "discovery" / "DISCOVERY-STATE-CLOSE.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8"
    )

    # 目录
    md = [
        "# 逐小节精读目录（《世界设计史》全书）",
        "",
        f"生成时间：{ts}",
        "",
        "一章一章读、一节一张卡。小节＝`full.md` 的 `## ` 标题；`·` 前缀是大节，无前缀是子节。",
        "只有标题、转写里没有正文的小节标 `empty`，不建知识元，只留一条缺口说明。",
        "",
        "| 章 | 大节/子节 | 已精读小节 | 知识元 | 关系 | 图 | 疑点 | 候选图 |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    cov_map = {p["chapter"]: p for p in cov["per_chapter"]}
    for p in cov["per_chapter"]:
        g = OUT / "graph" / f"{p['chapter']}-graph-candidate.html"
        md.append(
            f"| {p['chapter']} {p['label']} | — | {p['sections']} | {p['units']} | "
            f"{p['relations']} | {p['figures']} | {p['boundary_notes']} | "
            f"{'[打开](graph/' + g.name + ')' if g.is_file() else '未导出'} |"
        )
    md += [
        "",
        "## 四个文件各自回答什么",
        "",
        "| 文件 | 回答的问题 |",
        "|---|---|",
        "| `chapters/CHAPTER-COVERAGE-CLOSE.md` | 哪些章、哪些小节读过了，每节产出多少 |",
        "| `reviews/TYPE-BOUNDARY-REVIEW-CLOSE.md` | 15 类里哪些真在用、哪些类型边界最模糊 |",
        "| `reviews/THRESHOLD-AUDIT-CLOSE.md` | 缺口够不够转正门槛（结论：只到再评估） |",
        "| `pools/BOUNDARY-POOLS-CLOSE.md` | 所有边界疑点按类归并的池子 |",
        "| `discovery/DISCOVERY-STATE-CLOSE.md` | 图谱能不能出、为什么只能出候选图 |",
    ]
    (OUT / "close-reading" / "目录.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("[OK] 已渲染 6 份 md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
