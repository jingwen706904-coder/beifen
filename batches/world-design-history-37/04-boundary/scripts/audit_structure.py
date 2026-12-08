#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""第四步·结构体检（确定性）：在精读之前先看清书被转写成什么样。

只报事实，不下判断：
  1. 空标题：`## ` 后面没有正文（大节容器／整页图版／转写缺失，三者需人判）；
  2. 图注跳号：同一章内图号不连续；
  3. 无图注图片：有 image 行但没有 caption；
  4. 无图小节：正文有内容却 0 张图；
  5. 大节无子节：`·` 标题下直接跟另一个 `##`。

用法：python -B -X utf8 04-boundary/scripts/audit_structure.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
CR = REPO / "04-boundary" / "close-reading"
OUT = REPO / "04-boundary"


def main() -> int:
    files = sorted(CR.glob("workorders/ch*.json"))
    if not files:
        print("[FAIL] 没有工作单")
        return 2
    rows = []
    tot_empty = tot_nocap = tot_noimg = tot_gapnum = 0
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        ch = d["chapter"]
        empty = [s for s in d["sections"] if s["text_status"] == "empty"]
        nocap = [
            {"section": s["sid"], "image": g["image"], "line": g["image_line"]}
            for s in d["sections"]
            for g in s["figures"]
            if g["image"] and not g["caption_line"]
        ]
        noimg = [
            {"section": s["sid"], "title": s["title"], "chars": s["chars"]}
            for s in d["sections"]
            if s["chars"] >= 400 and not s["figures"]
        ]
        nums = sorted(
            {
                int(g["caption_no"].split(".")[1])
                for s in d["sections"]
                for g in s["figures"]
                if g["caption_no"]
            }
        )
        missing = []
        if nums:
            missing = [n for n in range(min(nums), max(nums) + 1) if n not in nums]
        empty_parts = [s for s in empty if s["level"] == 2]
        rows.append(
            {
                "chapter": ch,
                "label": d["label"],
                "sections": len(d["sections"]),
                "empty": len(empty),
                "empty_parts": len(empty_parts),
                "empty_titles": [s["title"] for s in empty][:8],
                "images_without_caption": len(nocap),
                "caption_number_gaps": missing,
                "text_sections_without_figure": len(noimg),
                "samples_no_figure": [x["title"] for x in noimg[:5]],
            }
        )
        tot_empty += len(empty)
        tot_nocap += len(nocap)
        tot_noimg += len(noimg)
        tot_gapnum += len(missing)

    audit = {
        "source": "04-boundary/close-reading/workorders/*.json",
        "chapters": len(rows),
        "totals": {
            "sections": sum(r["sections"] for r in rows),
            "empty_headings": tot_empty,
            "images_without_caption": tot_nocap,
            "caption_number_gaps": tot_gapnum,
            "text_sections_without_figure": tot_noimg,
        },
        "per_chapter": rows,
        "note": "空标题不等于空内容：可能是大节容器、整页图版、或转写缺失，需逐条人判；本脚本只报事实。",
    }
    (OUT / "reviews").mkdir(parents=True, exist_ok=True)
    (OUT / "reviews" / "STRUCTURE-AUDIT.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    md = [
        "# 结构体检（转写层，确定性统计）",
        "",
        f"共 {audit['chapters']} 章 / {audit['totals']['sections']} 个标题节点。",
        "",
        "| 项 | 数量 |",
        "|---|---:|",
        f"| 空标题节点（只有 `## `，无正文） | {tot_empty} |",
        f"| 有图无图注 | {tot_nocap} |",
        f"| 图号跳号 | {tot_gapnum} |",
        f"| 有正文但 0 图的小节 | {tot_noimg} |",
        "",
        "> 空标题不等于空内容：可能①大节容器（下面还有子节）②整页图版 ③转写缺失。"
        "脚本不判，交给精读卡逐条写 `boundary_notes`。",
        "",
        "| 章 | 标题节点 | 空 | 其中大节 | 有图无图注 | 图号跳号 | 正文无图 |",
        "|---|---:|---:|---:|---:|---|---:|",
    ]
    for r in rows:
        gaps = "、".join(f"{x:02d}" for x in r["caption_number_gaps"]) or "—"
        md.append(
            f"| {r['chapter']} {r['label']} | {r['sections']} | {r['empty']} | "
            f"{r['empty_parts']} | {r['images_without_caption']} | {gaps} | "
            f"{r['text_sections_without_figure']} |"
        )
    (OUT / "reviews" / "STRUCTURE-AUDIT.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8"
    )

    print(
        f"[OK] 空标题 {tot_empty} · 有图无图注 {tot_nocap} · 图号跳号 {tot_gapnum} · 正文无图 {tot_noimg}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
