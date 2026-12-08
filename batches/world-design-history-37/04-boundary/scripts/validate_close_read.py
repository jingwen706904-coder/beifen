#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""第四步·逐小节精读：校验器。

只校验机械事实，不做语义裁决：
  1. 章 → 小节必须**全覆盖**：工作单里每个 sid 都要有精读卡，不多不少；
  2. 每条证据的 line / quote 必须能在磁盘 full.md 的该行逐字复现；
  3. 类型必须取自第一步注册的 15 类（label 逐字），谓词必须取自受控表（73 条）；
  4. 图注行号与图片路径必须与工作单一致，且图片资产真实存在；
  5. 缺谓词/类型说不清 → 必须落成 boundary_notes，不许静默跳过。

用法：
  python -B -X utf8 04-boundary/scripts/validate_close_read.py
  python -B -X utf8 04-boundary/scripts/validate_close_read.py --chapter ch02 -v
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
REPO = HERE.parents[2]
KBS_ROOT = REPO.parent
CR = REPO / "04-boundary" / "close-reading"
WO = CR / "workorders"
EX = CR / "extracts"

TYPE_REG = REPO / "01-types" / "registry" / "kds-15.json"
REL_TYPES = (
    KBS_ROOT
    / "COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml"
)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def load_types() -> tuple[set[str], dict[str, str | None]]:
    d = json.loads(TYPE_REG.read_text(encoding="utf-8"))
    labels = {t["label_zh"] for t in d["types"]}
    by_label = {t["label_zh"]: t["id"] for t in d["types"]}
    return labels, by_label


def load_predicates() -> set[str]:
    s = REL_TYPES.read_text(encoding="utf-8")
    body = s.split("legacy_generic_types:", 1)[0]
    return set(re.findall(r"^\s*-\s+([a-z_]+)\s*$", body, re.M))


class Checker:
    def __init__(self, verbose: bool = False) -> None:
        self.errs: list[str] = []
        self.warns: list[str] = []
        self.verbose = verbose
        self.labels, self.label_to_id = load_types()
        self.preds = load_predicates()
        self.stats = {
            "chapters_expected": 0,
            "chapters_read": 0,
            "sections_expected": 0,
            "sections_read": 0,
            "sections_empty": 0,
            "units": 0,
            "units_admit": 0,
            "units_pending": 0,
            "units_reject": 0,
            "relations": 0,
            "relations_with_predicate": 0,
            "relations_predicate_gap": 0,
            "figures_expected": 0,
            "figures_linked": 0,
            "figures_caption_linked": 0,
            "boundary_notes": 0,
            "evidence_refs": 0,
            "evidence_reproduced": 0,
        }
        self.type_counts: dict[str, int] = {}
        self.note_kinds: dict[str, int] = {}
        self.unread: list[str] = []
        self.cur_path: str = ""
        self.cur_sha: str = ""

    def err(self, msg: str) -> None:
        self.errs.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def verify_ref(self, ref: dict, lines: list[str], where: str, lo: int, hi: int) -> bool:
        # 精读卡只允许引用本章源文件：path/sha256 可省略（继承本章），给出则必须一致
        p = ref.get("path") or self.cur_path
        sha = ref.get("sha256") or self.cur_sha
        ln = ref.get("line")
        q = ref.get("quote")
        self.stats["evidence_refs"] += 1
        if p != self.cur_path:
            self.err(f"{where} 跨章引用未支持：{p} != {self.cur_path}")
            return False
        if not p or not sha or not isinstance(ln, int) or not q:
            self.err(f"{where} 证据字段不全：{ref}")
            return False
        if not (lo <= ln <= hi):
            self.err(f"{where} 行号 {ln} 越出小节区间 [{lo},{hi}]")
            return False
        real = KBS_ROOT / p
        if not real.is_file():
            self.err(f"{where} 证据文件不存在：{p}")
            return False
        if sha256_file(real) != sha:
            self.err(f"{where} 证据 sha256 与磁盘不一致：{p}")
            return False
        text = lines[ln - 1] if 0 < ln <= len(lines) else ""
        if q not in text:
            self.err(f"{where} 引文无法在该行复现 L{ln}: {q[:60]!r}")
            return False
        self.stats["evidence_reproduced"] += 1
        return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", help="只校验某一章，如 ch02")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    ck = Checker(args.verbose)
    wos = sorted(WO.glob("ch*.json"))
    if not wos:
        print("[FAIL] 没有工作单，先运行 build_reading_packets.py")
        return 2

    cache: dict[str, list[str]] = {}
    per_ch: list[dict] = []

    for wpath in wos:
        ch = wpath.stem
        if args.chapter and ch != args.chapter:
            continue
        wo = json.loads(wpath.read_text(encoding="utf-8"))
        ck.stats["chapters_expected"] += 1
        ck.stats["sections_expected"] += len(wo["sections"])
        ck.stats["figures_expected"] += sum(len(s["figures"]) for s in wo["sections"])

        err0 = len(ck.errs)
        epath = EX / f"{ch}.json"
        if not epath.is_file():
            ck.unread.append(ch)
            continue
        ck.stats["chapters_read"] += 1
        ex = json.loads(epath.read_text(encoding="utf-8"))

        src = KBS_ROOT / wo["source"]["path"]
        if not src.is_file():
            ck.err(f"{ch} 源文件不存在：{wo['source']['path']}")
            continue
        if sha256_file(src) != wo["source"]["sha256"]:
            ck.err(f"{ch} 源文件 sha256 与工作单不一致（书被改动，须先重跑工作单）")
            continue
        if cache.get(ch) is None:
            cache[ch] = src.read_text(encoding="utf-8").splitlines()
        lines = cache[ch]
        ck.cur_path = wo["source"]["path"]
        ck.cur_sha = wo["source"]["sha256"]

        if ex.get("source_sha256") != wo["source"]["sha256"]:
            ck.err(f"{ex.get('chapter')} 精读卡登记的书 sha256 与磁盘不一致")

        got = {s["sid"]: s for s in ex.get("sections", [])}
        for s in wo["sections"]:
            sid = s["sid"]
            if sid not in got:
                ck.err(f"{ch} 漏读小节 {sid} {s['title']}")
                continue
            ck.stats["sections_read"] += 1
            card = got[sid]
            lo, hi = s["span"]
            if card.get("title") != s["title"]:
                ck.err(f"{sid} 小节名与工作单不一致：{card.get('title')!r} != {s['title']!r}")
            if card.get("heading_line") != s["heading_line"]:
                ck.err(f"{sid} 标题行号不一致")
            rd = card.get("read") or {}
            if rd.get("complete") is not True:
                ck.err(f"{sid} read.complete 不为 true")
            local: dict[str, str] = {}
            n_units = 0
            for u in card.get("units", []) or []:
                uid = u.get("uid") or ""
                where = f"{sid}/{uid or '<无uid>'}"
                if not re.fullmatch(rf"{sid}-u\d{{2,3}}", uid):
                    ck.err(f"{where} uid 命名不合规（应为 {sid}-uNN）")
                if uid in local:
                    ck.err(f"{where} uid 重复")
                local[uid] = u.get("name", "")
                name = (u.get("name") or "").strip()
                if not name:
                    ck.err(f"{where} 缺 name")
                typ = u.get("type")
                if typ not in ck.labels:
                    ck.err(f"{where} 类型 {typ!r} 不在 15 类注册表内")
                else:
                    ck.type_counts[typ] = ck.type_counts.get(typ, 0) + 1
                    want_id = ck.label_to_id.get(typ)
                    if u.get("type_id") != want_id:
                        ck.err(
                            f"{where} type_id={u.get('type_id')!r} 与注册表 {typ}→{want_id!r} 不一致"
                        )
                dec = u.get("decision")
                if dec not in ("admit", "pending", "reject"):
                    ck.err(f"{where} decision {dec!r} 非 admit/pending/reject")
                else:
                    ck.stats["units_" + dec] += 1
                evs = u.get("evidence") or []
                if not evs:
                    ck.err(f"{where} 无证据（发现对象必须带来源陈述）")
                for e in evs:
                    ck.verify_ref(e, lines, where, lo, hi)
                n_units += 1
            ck.stats["units"] += n_units

            for r in card.get("relations", []) or []:
                rid = r.get("rid") or "<无rid>"
                where = f"{sid}/{rid}"
                for end in ("subject_uid", "object_uid"):
                    uid = r.get(end)
                    if not uid:
                        ck.err(f"{where} 缺 {end}")
                        continue
                    if uid.startswith(sid + "-"):
                        if uid not in local:
                            ck.err(f"{where} {end}={uid} 不在本小节知识元内")
                    elif not re.fullmatch(r"ch\d{2}-s\d{2}-u\d{2,3}", uid):
                        ck.err(f"{where} {end}={uid} 不是合法 uid")
                pred = r.get("predicate")
                if pred is None:
                    ck.stats["relations_predicate_gap"] += 1
                    if not (r.get("predicate_gap_note") or "").strip():
                        ck.err(f"{where} predicate=null 但未写 predicate_gap_note")
                elif pred not in ck.preds:
                    ck.err(f"{where} 谓词 {pred!r} 不在受控表 73 条内")
                else:
                    ck.stats["relations_with_predicate"] += 1
                if not (r.get("direction_basis") or "").strip():
                    ck.err(f"{where} 缺 direction_basis（方向依据）")
                evs = r.get("evidence") or []
                if not evs:
                    ck.err(f"{where} 关系无证据")
                for e in evs:
                    ck.verify_ref(e, lines, where, lo, hi)
                ck.stats["relations"] += 1

            wfigs = {f["caption_no"]: f for f in s["figures"] if f["caption_no"]}
            wfigs_img = {f["image"]: f for f in s["figures"] if f["image"]}
            gfigs = card.get("figures") or []
            if len(gfigs) != len(s["figures"]):
                ck.err(
                    f"{sid} 图示数不符：工作单 {len(s['figures'])}，精读卡 {len(gfigs)}"
                )
            for gf in gfigs:
                where = f"{sid}/{gf.get('fid') or '<无fid>'}"
                no = gf.get("caption_no")
                wf = wfigs.get(no) if no else wfigs_img.get(gf.get("image"))
                if not wf:
                    ck.err(
                        f"{where} 图号 {no!r} / 图片 {gf.get('image')!r} 不在工作单该小节内"
                    )
                    continue
                if gf.get("caption_line") != wf["caption_line"]:
                    ck.err(f"{where} 图注行号与工作单不一致")
                if (gf.get("caption_quote") or "") != (wf["caption_quote"] or ""):
                    ck.err(f"{where} 图注原文与工作单不一致（不得改写图注）")
                if wf["image_line"]:
                    if gf.get("image") != wf["image"]:
                        ck.err(f"{where} 图片路径与工作单不一致")
                    if not (KBS_ROOT.parent / "世界设计史").exists():
                        ck.warn("书根目录不可达，跳过图片存在性检查")
                    else:
                        absimg = None
                        for p in (KBS_ROOT.parent / "世界设计史").glob(
                            f"*_解析结果/{wo['label']}/{wf['image']}"
                        ):
                            absimg = p
                            break
                        if absimg is None or not absimg.is_file():
                            ck.err(f"{where} 图片资产不存在：{wf['image']}")
                        else:
                            ck.stats["figures_linked"] += 1
                if wf["caption_line"]:
                    ck.stats["figures_caption_linked"] += 1
                shows = (gf.get("shows") or "").strip()
                if len(shows) < 8 or shows.lower() in {"x", "无", "待补", "待定", "todo", "none"}:
                    ck.err(f"{where} shows 过短或为占位：{shows!r}")
                for uid in gf.get("linked_uids") or []:
                    if uid not in local and not re.fullmatch(
                        r"ch\d{2}-s\d{2}-u\d{2,3}", uid
                    ):
                        ck.err(f"{where} linked_uids 含非法 uid {uid}")

            if s.get("text_status") == "empty":
                self_empty = True
                if card.get("units"):
                    ck.err(f"{sid} 是空小节（转写无正文），不得凭空建知识元")
                if card.get("relations"):
                    ck.err(f"{sid} 是空小节（转写无正文），不得凭空建关系")
                if not (card.get("boundary_notes") or []):
                    ck.err(f"{sid} 空小节必须留下一条 boundary_note 说明为空的原因")
                ck.stats["sections_empty"] += 1

            for nb in card.get("boundary_notes", []) or []:
                kind = nb.get("kind")
                if not kind:
                    ck.err(f"{sid} boundary_note 缺 kind")
                else:
                    ck.note_kinds[kind] = ck.note_kinds.get(kind, 0) + 1
                if len((nb.get("note") or "").strip()) < 10:
                    ck.err(f"{sid} boundary_note 的 note 过短或为空")
                ck.stats["boundary_notes"] += 1

        extra = set(got) - {s["sid"] for s in wo["sections"]}
        if extra:
            ck.err(f"{ch} 出现工作单之外的 sid：{sorted(extra)}")

        ch_errs = ck.errs[err0:]
        per_ch.append(
            {
                "chapter": ch,
                "status": "PASS" if not ch_errs else "FAIL",
                "errors": len(ch_errs),
                "label": wo["label"],
                "sections": len(wo["sections"]),
                "units": sum(len(s.get("units") or []) for s in got.values()),
                "relations": sum(len(s.get("relations") or []) for s in got.values()),
                "figures": sum(len(s.get("figures") or []) for s in got.values()),
                "boundary_notes": sum(
                    len(s.get("boundary_notes") or []) for s in got.values()
                ),
            }
        )

    st = ck.stats
    status = "PASS" if not ck.errs else "FAIL"
    print(
        f"[{status}] 章 {st['chapters_read']}/{st['chapters_expected']} · "
        f"小节 {st['sections_read']}/{st['sections_expected']} · "
        f"知识元 {st['units']}（admit {st['units_admit']} / pending {st['units_pending']} / reject {st['units_reject']}）· "
        f"关系 {st['relations']}（带谓词 {st['relations_with_predicate']} / 谓词缺口 {st['relations_predicate_gap']}）· "
        f"图示 {st['figures_caption_linked']}/{st['figures_expected']} · "
        f"证据复现 {st['evidence_reproduced']}/{st['evidence_refs']} · "
        f"边界疑点 {st['boundary_notes']}"
    )
    if ck.unread:
        print(f"  未精读章：{'、'.join(ck.unread)}")
    if ck.type_counts:
        print(
            "  类型分布："
            + "，".join(f"{k}{v}" for k, v in sorted(ck.type_counts.items(), key=lambda x: -x[1]))
        )
    if ck.note_kinds:
        print("  疑点类型：" + "，".join(f"{k}{v}" for k, v in ck.note_kinds.items()))
    if ck.warns:
        for w in ck.warns[:10]:
            print("  [WARN]", w)
    if ck.errs:
        print(f"\n  错误 {len(ck.errs)} 条：")
        for e in ck.errs[: (40 if not args.verbose else 400)]:
            print("   -", e)

    status_map = {
        p["chapter"]: {
            "status": p["status"],
            "sections": p["sections"],
            "units": p["units"],
            "relations": p["relations"],
            "figures": p["figures"],
            "boundary_notes": p["boundary_notes"],
            "errors": p.get("errors", 0),
        }
        for p in per_ch
    }
    (CR / "status.json").write_text(
        json.dumps(status_map, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    out = {
        "status": status,
        "stats": st,
        "type_counts": ck.type_counts,
        "note_kinds": ck.note_kinds,
        "unread_chapters": ck.unread,
        "per_chapter": per_ch,
        "errors": ck.errs,
        "warnings": ck.warns,
    }
    (REPO / "04-boundary" / "reports").mkdir(parents=True, exist_ok=True)
    (REPO / "04-boundary" / "reports" / "CLOSE-READ-VALIDATION.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
