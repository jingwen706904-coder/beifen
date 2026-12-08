#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""第四步·逐小节精读：阅读工作单生成器。

职责单一：把《世界设计史》两卷的 `*_解析结果/<章>/full.md` 切成「章 → 小节」，
为每个小节固定：行区间、逐字标题、逐字正文（带行号）、图注、图片资产是否存在。

本脚本**不做语义判断**：不判类型、不判关系、不判角色、不建卡。
它只把「要读的东西」按行号钉死，供阅读 Agent 逐小节精读，供校验器逐条复现。

用法：
  python -B -X utf8 04-boundary/scripts/build_reading_packets.py
  python -B -X utf8 04-boundary/scripts/build_reading_packets.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]                      # my-agent
KBS_ROOT = REPO.parent                      # 知识库
BOOK_ROOT = KBS_ROOT.parent / "世界设计史"   # Desktop/世界设计史
OUT = REPO / "04-boundary" / "close-reading"

CHAP_RE = re.compile(r"第(\d+)章")
FIG_RE = re.compile(r"^图\s*(\d+)\.(\d+)\s*[：:]")
IMG_RE = re.compile(r"!\[\]\((images/[^)]+)\)")
# 参考文献区起点：其后的所有标题都不算正文小节
TAIL_RE = re.compile(r"参考文献|文献综述|参考书目|索引|图片来源|译名对照")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_lines(p: Path) -> list[str]:
    return p.read_text(encoding="utf-8", errors="strict").splitlines()


def chapter_dirs() -> list[dict]:
    """按章号排序返回真实章节目录（只取 第N章，不含目录/序/总论/参考文献）。"""
    out: list[dict] = []
    for vol in ("世界设计史I_解析结果", "世界设计史II_解析结果"):
        base = BOOK_ROOT / vol
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if not d.is_dir():
                continue
            m = CHAP_RE.search(d.name)
            if not m:
                continue
            md = d / "full.md"
            if not md.is_file():
                continue
            out.append(
                {
                    "no": int(m.group(1)),
                    "label": d.name,
                    "volume": vol.split("_")[0],
                    "dir": d,
                    "full_md": md,
                }
            )
    out.sort(key=lambda x: x["no"])
    return out


def parse_chapter(ch: dict, kbs_rel_base: str) -> dict:
    lines = read_lines(ch["full_md"])
    digest = sha256_file(ch["full_md"])
    rel = os.path.relpath(ch["full_md"], KBS_ROOT).replace("\\", "/")

    heads: list[tuple[int, str]] = []
    for i, ln in enumerate(lines, 1):
        if ln.startswith("## "):
            t = ln[3:].strip()
            heads.append((i, t))

    # 正文小节的结束边界：第一个「参考文献」类标题
    tail_from = len(lines) + 1
    for ln, t in heads:
        if TAIL_RE.search(t):
            tail_from = ln
            break

    sections: list[dict] = []
    for idx, (ln, t) in enumerate(heads):
        if not t or ln >= tail_from:
            continue
        end = (heads[idx + 1][0] - 1) if idx + 1 < len(heads) else len(lines)
        end = min(end, tail_from - 1)
        body: list[dict] = []
        paras = 0
        figs: list[dict] = []
        for j in range(ln + 1, end + 1):
            raw = lines[j - 1]
            body.append({"line": j, "text": raw})
            s = raw.strip()
            if not s:
                continue
            if IMG_RE.search(s):
                figs.append(
                    {
                        "image_line": j,
                        "image": IMG_RE.search(s).group(1),
                        "image_line_quote": s,
                        "caption_no": None,
                        "caption_line": None,
                        "caption_quote": None,
                    }
                )
                continue
            if FIG_RE.match(s):
                m = FIG_RE.match(s)
                no = f"{int(m.group(1))}.{int(m.group(2)):02d}"
                fig = {
                    "image_line": None,
                    "image": None,
                    "image_line_quote": None,
                    "caption_no": no,
                    "caption_line": j,
                    "caption_quote": s,
                }
                # 图注紧邻的下一行若是图注续行（版权信息/年份续写），并入 caption_rest
                rest: list[dict] = []
                k = j + 1
                while k <= end:
                    t2 = lines[k - 1].strip()
                    if not t2 or IMG_RE.search(t2) or FIG_RE.match(t2):
                        break
                    if t2.startswith("版权信息") or len(t2) < 80:
                        rest.append({"line": k, "text": t2})
                        k += 1
                        if t2.startswith("版权信息"):
                            break
                        continue
                    break
                fig["caption_rest"] = rest
                figs.append(fig)
                continue
            if s.startswith("版权信息"):
                continue
            paras += 1

        # 图片行与图注行互相配对：一条图注只能用一次（±4 行内最近，距离相同优先取图后）
        used_caps: set[int] = set()
        for f in sorted([x for x in figs if x["image_line"]], key=lambda x: x["image_line"]):
            if f["caption_line"]:
                continue
            cand = [
                g
                for g in figs
                if g["caption_line"]
                and g["caption_line"] not in used_caps
                and abs(g["caption_line"] - f["image_line"]) <= 4
            ]
            if not cand:
                continue
            g = min(
                cand,
                key=lambda g: (
                    abs(g["caption_line"] - f["image_line"]),
                    0 if g["caption_line"] > f["image_line"] else 1,
                ),
            )
            f["caption_no"] = g["caption_no"]
            f["caption_line"] = g["caption_line"]
            f["caption_quote"] = g["caption_quote"]
            f["caption_rest"] = g.get("caption_rest", [])
            used_caps.add(g["caption_line"])
            g["_merged"] = True
        clean: list[dict] = []
        for f in figs:
            merged = f.pop("_merged", False)
            if merged and not f["image_line"]:
                continue          # 已被图片行吸收的图注，不重复计一份
            f["asset_exists"] = bool(
                f["image"] and (ch["dir"] / f["image"]).is_file()
            )
            clean.append(f)
        dedup: list[dict] = []
        seen_caption: set[int] = set()
        for f in clean:
            if f["image_line"]:
                dedup.append(f)
            elif f["caption_line"] and f["caption_line"] not in seen_caption:
                seen_caption.add(f["caption_line"])
                dedup.append(f)

        chars = sum(len(x["text"]) for x in body if x["text"].strip())
        is_part = lines[ln - 1].startswith("## ·")
        sections.append(
            {
                "sid": f"ch{ch['no']:02d}-s{len(sections)+1:02d}",
                "level": 2 if is_part else 3,
                "level_kind": "大节" if is_part else "子节",
                "text_status": "empty" if chars == 0 else ("thin" if chars < 200 else "ok"),
                "title": t.lstrip("·").strip(),
                "heading_quote": lines[ln - 1],
                "heading_line": ln,
                "span": [ln, end],
                "paragraphs": paras,
                "chars": chars,
                "figures": dedup,
                "text": [x for x in body if x["text"].strip()],
            }
        )

    # 父子关系只按「最近的前一个大节」机械挂接，不推断语义层级
    parent = None
    for sec in sections:
        if sec["level"] == 2:
            parent = sec["sid"]
            sec["parent_sid"] = None
        else:
            sec["parent_sid"] = parent

    imgs = sorted((ch["dir"] / "images").glob("*")) if (ch["dir"] / "images").is_dir() else []
    return {
        "chapter": f"ch{ch['no']:02d}",
        "no": ch["no"],
        "label": ch["label"],
        "volume": ch["volume"],
        "source": {
            "path": rel,
            "sha256": digest,
            "line_count": len(lines),
            "bytes": ch["full_md"].stat().st_size,
        },
        "images_on_disk": len(imgs),
        "sections": sections,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只报告，不写文件")
    args = ap.parse_args()

    dirs = chapter_dirs()
    if not dirs:
        print(f"[FAIL] 未找到章节目录：{BOOK_ROOT}")
        return 2

    chapters = [parse_chapter(ch, str(KBS_ROOT)) for ch in dirs]
    wdir = OUT / "workorders"
    wdir.mkdir(parents=True, exist_ok=True)

    tot_sec = tot_fig = tot_img = tot_missing = 0
    index_ch: list[dict] = []
    for c in chapters:
        n_sec = len(c["sections"])
        n_fig = sum(len(s["figures"]) for s in c["sections"])
        n_cap = sum(1 for s in c["sections"] for f in s["figures"] if f["caption_line"])
        n_missing = sum(
            1
            for s in c["sections"]
            for f in s["figures"]
            if f["image"] and not f["asset_exists"]
        )
        tot_sec += n_sec
        tot_fig += n_fig
        tot_img += n_cap
        tot_missing += n_missing
        index_ch.append(
            {
                "chapter": c["chapter"],
                "label": c["label"],
                "volume": c["volume"],
                "source_path": c["source"]["path"],
                "source_sha256": c["source"]["sha256"],
                "line_count": c["source"]["line_count"],
                "sections": n_sec,
                "parts": sum(1 for x in c["sections"] if x["level"] == 2),
                "subsections": sum(1 for x in c["sections"] if x["level"] == 3),
                "empty_sections": sum(1 for x in c["sections"] if x["text_status"] == "empty"),
                "figure_rows": n_fig,
                "captions": n_cap,
                "images_on_disk": c["images_on_disk"],
                "missing_assets": n_missing,
                "section_ids": [s["sid"] for s in c["sections"]],
            }
        )
        if not args.check:
            (wdir / f"{c['chapter']}.json").write_text(
                json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8"
            )

    idx = {
        "book_root": str(BOOK_ROOT).replace("\\", "/"),
        "scope": "第1—37章正文；目录/序/总论/个人附记/参考文献/译后记不计入精读范围",
        "chapters": len(chapters),
        "sections": tot_sec,
        "parts": sum(1 for c in chapters for x in c["sections"] if x["level"] == 2),
        "subsections": sum(1 for c in chapters for x in c["sections"] if x["level"] == 3),
        "empty_sections": sum(
            1 for c in chapters for x in c["sections"] if x["text_status"] == "empty"
        ),
        "figure_rows": tot_fig,
        "captions": tot_img,
        "missing_assets": tot_missing,
        "per_chapter": index_ch,
    }
    if not args.check:
        (OUT / "index.json").write_text(
            json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8"
        )
    print(
        f"[OK] chapters={len(chapters)} sections={tot_sec} "
        f"(大节 {idx['parts']} / 子节 {idx['subsections']} / 空 {idx['empty_sections']}) "
        f"figure_rows={tot_fig} "
        f"captions={tot_img} missing_assets={tot_missing}"
    )
    for c in index_ch:
        print(
            f"  {c['chapter']} {c['label'][:28]:<30} 小节={c['sections']:>3} "
            f"图注={c['captions']:>3} 资产={c['images_on_disk']:>3} 缺={c['missing_assets']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
