#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""my-agent 第四步：知识元类型的边界审查与发现。

严格边界：
  * 只读取真实存在的输入，不改写任何源文件或前三步注册表；
  * 每条观测带 path + sha256 + line + 逐字 quote；
  * 脚本不裁决语义：不新增类型/字段/谓词、不写 P4 判定问、不建 Topic/Theme/Dimension/Domain；
  * 门槛命中只表示「可进入再评估」，不等于转正或实施；
  * 章节未交付时覆盖台账 NO_INPUT、0 行，绝不把论文逐段台账冒充章节覆盖。

只用 Python 标准库。运行：python -X utf8 adapt_boundary.py [--mode run|chapters|anchors|close-loop]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOUND = HERE.parent
AGENT = BOUND.parent
ROOT = AGENT.parent

CONFIG = BOUND / "config" / "boundary-rules.json"
REVIEWS = BOUND / "reviews"
POOLS = BOUND / "pools"
DISC = BOUND / "discovery"
CHAP = BOUND / "chapters"
REPORTS = BOUND / "reports"

BATCH = AGENT / "02-units" / "batches" / "ArtDeco-KU"
ADBOOK = AGENT / "02-units" / "batches" / "ADBook-KU"
LIB = AGENT / "03-workflow" / "实源工作流"
RUN = LIB / "runs" / "879c2e152101d9a2"

REG_KDS = AGENT / "01-types" / "registry" / "kds-15.json"
REG_ACTIVE = AGENT / "01-types" / "registry" / "active-types.json"
STEP2_GAPS = AGENT / "02-units" / "corpus" / "gaps.json"
STEP3_PROPOSALS = AGENT / "03-workflow" / "proposals" / "CHANGE-PROPOSALS.json"
STEP3_BASELINE = AGENT / "03-workflow" / "config" / "workflow-baseline.json"
CHAPTER_INVENTORY = AGENT / "sources" / "chapter-inventory.json"

BATCH_CFG = BATCH / "01-rules" / "batch.json"
CATALOG = BATCH / "04-processing" / "catalog.jsonl"
DECISIONS = BATCH / "04-processing" / "decisions.json"
REL_CAND = BATCH / "04-processing" / "relation-candidates.jsonl"
BATCH_GAPS = BATCH / "04-processing" / "gaps.md"
UNIT_INDEX = BATCH / "03-knowledge" / "units" / "_index.json"
SOURCE_REG = BATCH / "02-sources" / "registry.yml"
ADBOOK_TOC = ADBOOK / "02-sources" / "ADB03.md"
ADBOOK_CFG = ADBOOK / "01-rules" / "batch.json"
ADBOOK_ADAPT = ADBOOK / "TYPE-ADAPTATION.md"

LIB_CFG = LIB / "配置.json"
MANIFEST = RUN / "manifest.json"
SECTIONS = RUN / "sections.jsonl"
FIGURES = RUN / "figures.jsonl"
LIB_STATUS = RUN / "status.json"
LIB_RECHECK = RUN / "待复核.md"
LIB_REVIEWS = LIB / "复读记录.json"
LIB_ADJUST = RUN / "调整记录.json"

PROMOTED_STATUSES = {"promoted", "applied", "implemented", "admit", "confirmed"}
PLACEHOLDER = re.compile(r"<[^>\n]{1,80}>|TODO|待补|FIXME|\bTBD\b")
CHAPTER_DIR = re.compile(r"第\s*([0-9一二三四五六七八九十百]+)\s*章")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def jval(v) -> str:
    """把 Python 值写成 JSON 字面（null / true / false），不把 None/True/False 直出到报告。"""
    return json.dumps(v, ensure_ascii=False)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def md(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


class Doc:
    def __init__(self, rel: str):
        self.rel = rel.replace("\\", "/")
        self.path = ROOT / self.rel
        if not self.path.is_file():
            raise FileNotFoundError(f"规则/观测来源缺失，终止：{self.rel}")
        self.raw = self.path.read_bytes()
        self.digest = sha(self.raw)
        self.lines = self.raw.decode("utf-8-sig").splitlines()

    def find(self, needle: str) -> tuple[int, int]:
        hits = [i + 1 for i, l in enumerate(self.lines) if needle in l]
        return hits[0] if hits else 0, len(hits)

    def ref(self, line: int, key: str | None = None, value=None, limit: int = 300) -> dict:
        if not (1 <= line <= len(self.lines)):
            raise ValueError(f"行号越界：{self.rel}:{line}")
        raw = self.lines[line - 1].strip()
        quote = raw[:limit] if len(raw) > limit else raw
        out = {"path": self.rel, "sha256": self.digest, "line": line, "quote": quote}
        if key is not None:
            out["key"] = key
            out["value"] = value
        return out


class Docs:
    def __init__(self):
        self.cache: dict[str, Doc] = {}

    def get(self, rel: str) -> Doc:
        rel = rel.replace("\\", "/")
        if rel not in self.cache:
            self.cache[rel] = Doc(rel)
        return self.cache[rel]

    def rel_of(self, p: Path) -> str:
        return p.resolve().relative_to(ROOT).as_posix()

    def anchor_ref(self, rel: str, needle: str, key: str | None = None, value=None) -> dict:
        """规则锚定：必须唯一命中，否则终止。"""
        d = self.get(rel)
        line, count = d.find(needle)
        if line == 0:
            raise ValueError(f"锚定文本在磁盘上不存在，终止：{rel} :: {needle}")
        if count != 1:
            raise ValueError(f"锚定文本不唯一（{count} 处），终止：{rel} :: {needle}")
        return d.ref(line, key, value)

    def anchor_ref_first(self, rel: str, needle: str, key: str | None = None, value=None) -> dict:
        """观测定位：允许同一文本在同一文件出现多次，取首个命中并如实记录命中数。"""
        d = self.get(rel)
        line, count = d.find(needle)
        if line == 0:
            raise ValueError(f"观测文本在磁盘上不存在，终止：{rel} :: {needle}")
        out = d.ref(line, key, value)
        out["match_count"] = count
        return out


D = Docs()


def obs(rel: str, needle: str, key: str, value) -> dict:
    """观测值 + 该值在磁盘文件里的真实行号与逐字原文（首个命中，记录命中数）。"""
    return D.anchor_ref_first(rel, needle, key, value)


def obs_at(rel: str, line: int, key: str, value) -> dict:
    return D.get(rel).ref(line, key, value)


def jload(p: Path):
    if not p.is_file():
        raise FileNotFoundError(f"观测输入缺失，终止：{D.rel_of(p)}")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def jlines(p: Path) -> list[tuple[int, dict]]:
    if not p.is_file():
        raise FileNotFoundError(f"观测输入缺失，终止：{D.rel_of(p)}")
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
        if line.strip():
            out.append((i, json.loads(line)))
    return out


# ---------------------------------------------------------------- 规则锚定
def resolve_anchors() -> dict:
    cfg = jload(CONFIG)
    out = {}
    for a in cfg["anchors"]:
        rel = cfg["sources"][a["source_id"]]
        d = D.get(rel)
        line, count = d.find(a["needle"])
        if line == 0 or count != 1:
            raise ValueError(f"锚定解析失败（hits={count}）：{a['id']} {rel} :: {a['needle']}")
        out[a["id"]] = {
            "anchor_id": a["id"], "category": a["category"], "label": a["label"],
            "source_id": a["source_id"], "needle": a["needle"],
            "source_ref": d.ref(line),
        }
    return out


# ---------------------------------------------------------------- 输入观测
def load_inputs() -> dict:
    rel = lambda p: D.rel_of(p)
    kds = jload(REG_KDS)
    active = jload(REG_ACTIVE)
    bcfg = jload(BATCH_CFG)
    idx = jload(UNIT_INDEX)
    dec = jload(DECISIONS)
    sreg = jload(SOURCE_REG)["sources"]
    cat = jlines(CATALOG)
    relc = jlines(REL_CAND)
    sec = jlines(SECTIONS)
    fig = jlines(FIGURES)
    man = jload(MANIFEST)
    st = jload(LIB_STATUS)
    lcfg = jload(LIB_CFG)
    step2 = jload(STEP2_GAPS)
    step3 = jload(STEP3_PROPOSALS)
    baseline = jload(STEP3_BASELINE)
    inv = jload(CHAPTER_INVENTORY)
    recheck_md = D.get(rel(LIB_RECHECK)).lines
    gaps_md = D.get(rel(BATCH_GAPS)).lines
    reviews = jload(LIB_REVIEWS)
    adjust = jload(LIB_ADJUST)
    adbook_cfg = jload(ADBOOK_CFG)
    toc_rel = D.rel_of(ADBOOK_TOC)
    toc_lines = D.get(toc_rel).lines
    adbook_adapt_rel = D.rel_of(ADBOOK_ADAPT)
    adbook_adapt_lines = D.get(adbook_adapt_rel).lines

    return {
        "adbook_cfg": adbook_cfg, "toc_lines": toc_lines,
        "toc_rel": toc_rel, "adbook_adapt_lines": adbook_adapt_lines,
        "kds": kds, "active": active, "bcfg": bcfg, "idx": idx, "dec": dec,
        "sreg": sreg, "cat": cat, "relc": relc, "sec": sec, "fig": fig,
        "man": man, "st": st, "lcfg": lcfg, "step2": step2, "step3": step3,
        "baseline": baseline, "inv": inv, "recheck_md": recheck_md,
        "gaps_md": gaps_md, "reviews": reviews, "adjust": adjust,
        "rel": {
            "kds": rel(REG_KDS), "active": rel(REG_ACTIVE), "bcfg": rel(BATCH_CFG),
            "idx": rel(UNIT_INDEX), "dec": rel(DECISIONS), "sreg": rel(SOURCE_REG),
            "cat": rel(CATALOG), "relc": rel(REL_CAND), "gaps": rel(BATCH_GAPS),
            "sec": rel(SECTIONS), "fig": rel(FIGURES), "man": rel(MANIFEST),
            "st": rel(LIB_STATUS), "lcfg": rel(LIB_CFG), "inv": rel(CHAPTER_INVENTORY),
            "step2": rel(STEP2_GAPS), "step3": rel(STEP3_PROPOSALS),
            "baseline": rel(STEP3_BASELINE), "recheck": rel(LIB_RECHECK),
            "reviews": rel(LIB_REVIEWS), "adjust": rel(LIB_ADJUST),
            "adbook_cfg": rel(ADBOOK_CFG), "adbook_toc": rel(ADBOOK_TOC),
            "adbook_adapt": rel(ADBOOK_ADAPT),
        },
    }


# ------------------------------------------------- 1. 类型边界审查
def build_type_review(I: dict, A: dict) -> dict:
    kds = I["kds"]
    r = I["rel"]
    types = kds["types"]
    registered = []
    for t in types:
        zh = t.get("label_zh")
        needle = f'"label_zh": "{zh}"'
        registered.append({
            "label_zh": zh, "id": t.get("id"),
            "registry_question": t.get("question"),
            "registry_admission_test": t.get("admission_test"),
            "source_ref": obs(r["kds"], needle, "label_zh", zh),
        })
    reg_zh = [x["label_zh"] for x in registered]

    used_labels = list(I["bcfg"]["directories"].keys())
    used_refs = []
    for zh, folder in I["bcfg"]["directories"].items():
        used_refs.append({
            "label_zh": zh, "folder": folder,
            "source_ref": obs(r["bcfg"], f'"{zh}": "{folder}"', zh, folder),
        })

    idx_counter = Counter(x["type"] for x in I["idx"])
    cat_counter = Counter(x.get("type") for x, _ in [(d, 0) for _, d in I["cat"]] if x.get("decision") == "admit")
    unused = [x for x in reg_zh if x not in used_labels]
    null_id_used = [x["label_zh"] for x in registered if x["id"] is None and x["label_zh"] in used_labels]

    # 真实的 P4 判定问：来自 catalog.jsonl 的 type_test，按类型汇总，不新造
    by_type: dict[str, dict] = {}
    for ln, row in I["cat"]:
        if row.get("decision") != "admit" or not row.get("type_test"):
            continue
        slot = by_type.setdefault(row["type"], {
            "label_zh": row["type"], "decision_question_verbatim": row["type_test"],
            "admitted_objects": 0, "sample_refs": [], "distinct_questions": set(),
        })
        slot["admitted_objects"] += 1
        slot["distinct_questions"].add(row["type_test"])
        if len(slot["sample_refs"]) < 2:
            slot["sample_refs"].append({
                "object_name": row["name"],
                "source_ref": obs_at(r["cat"], ln, "type_test", row["type_test"]),
            })
    reg_map = {x["label_zh"]: x for x in registered}
    questions = []
    for zh, s in sorted(by_type.items(), key=lambda kv: -kv[1]["admitted_objects"]):
        reg = reg_map.get(zh, {})
        questions.append({
            "label_zh": zh,
            "decision_question_verbatim": s["decision_question_verbatim"],
            "registry_question": reg.get("registry_question"),
            "registry_admission_test": reg.get("registry_admission_test"),
            "matches_registry_admission_test":
                reg.get("registry_admission_test") == s["decision_question_verbatim"],
            "registry_ref": reg.get("source_ref"),
            "distinct_question_count": len(s["distinct_questions"]),
            "admitted_objects": s["admitted_objects"],
            "sample_refs": s["sample_refs"],
            "p4_anchor": A["R01"]["source_ref"],
            "note": "判定问逐字摘自批次分类账 type_test；与第一步注册表 admission_test 逐字比对，不改写、不新增、不裁决。",
        })

    # 相邻类型对：只用真实存在的对象与上面真实存在的判定问成对陈列
    qmap = {q["label_zh"]: q["decision_question_verbatim"] for q in questions}
    name_by_type: dict[str, list[str]] = defaultdict(list)
    for x in I["idx"]:
        name_by_type[x["type"]].append(x["title"])

    pairs_spec = [
        ("建筑", "作品", "同为人工制品，判定问分别落在「不可移动／可进入」与「可移动／可观看」"),
        ("术语", "观念", "同为抽象对象，判定问分别落在「一个具体词」与「需一个以上术语的思想整体」"),
        ("文化", "事件", "同为群体现象，判定问分别落在「无固定组织边界」与「有起止时间与参与者」"),
        ("出版物", "作品", "同一《新家》期刊与它的封面分别归档，判定问分别落在「书目身份」与「可观看」"),
        ("地点", "建筑", "同一纳皮尔城市与州立剧院分别归档，判定问分别落在「在……之内」与「被建造」"),
    ]
    pairs = []
    for a, b, hint in pairs_spec:
        if a not in qmap or b not in qmap:
            continue
        pairs.append({
            "pair": [a, b],
            "observation": hint,
            "question_a_verbatim": qmap[a], "question_b_verbatim": qmap[b],
            "real_objects_a": name_by_type.get(a, [])[:2],
            "real_objects_b": name_by_type.get(b, [])[:2],
            "p4_anchor": A["R01"]["source_ref"],
            "needs_agent_decision": True,
            "single_discriminating_question": None,
            "decision": "pending_agent_review",
            "note": "相邻关系与判定问的合并均须 Agent 按 P4 语义裁决；脚本只陈列真实对象与源批次已写出的判定问，不写新判定问、不改既有卡。",
        })

    other = []
    for ln, row in I["cat"]:
        if row.get("decision") in ("pending", "reject"):
            other.append({
                "name": row["name"], "decision": row["decision"],
                "type_in_source": row.get("type"),
                "basis": row.get("basis"),
                "source_ref": obs_at(r["cat"], ln, "decision", row["decision"]),
            })

    dec_other = I["dec"].get("other", [])
    other_from_decisions = [
        {"name": x["name"], "decision": x.get("decision"), "reason": x.get("reason"),
         "source_ref": obs(r["dec"], f'"name": "{x["name"]}"', "name", x["name"])}
        for x in dec_other
    ]

    review = {
        "generated_at": stamp(),
        "scope": "第四步类型边界审查；只观察与陈列，不裁决、不晋升、不修改既有卡或注册表。",
        "global_active_system_id": I["active"].get("active_system_id"),
        "global_baseline_ref": obs(r["active"], '"active_system_id"', "active_system_id", I["active"].get("active_system_id")),
        "batch_system_id": I["bcfg"]["system_id"],
        "batch_baseline_ref": obs(r["bcfg"], '"system_id"', "system_id", I["bcfg"]["system_id"]),
        "baseline_status_note": "真实批次自带独立的 kds-15 配置；全局 active-types.json 仍为 null。本步不替用户把全局基线改成批次的取值。",
        "batch_decisions_baseline_ref": obs(r["dec"], '"baseline"', "baseline", I["dec"].get("baseline")),
        "registered_type_count": len(registered),
        "used_type_count": len(used_labels),
        "unused_types": unused,
        "unused_note": "未使用只表示本批 20 篇文献未出现可明确识别且有实质陈述的该类对象；不等于应删除或应合并（P8 进池不删除）。",
        "null_id_types_used_in_batch": null_id_used,
        "null_id_note": "第一步注册表里这些类型没有文档写出的英文 id，保持 null；真实批次用中文类型名建卡。本步不按常识补 id。",
        "registered_types": registered,
        "used_types": used_refs,
        "unit_index_type_counts": dict(idx_counter),
        "unit_index_ref": obs(r["idx"], '"ku_id": "units/persons/liu-jipiao"',
                              "ku_id", "units/persons/liu-jipiao"),
        "catalog_admit_type_counts": dict(cat_counter),
        "catalog_ref": obs_at(r["cat"], 1, "decision", "admit"),
        "p4_decision_questions_observed": questions,
        "adjacent_type_pairs": pairs,
        "adjacent_pair_count": len(pairs),
        "other_pool_from_catalog": other,
        "other_pool_from_decisions": other_from_decisions,
        "other_pool_note": "pending / reject 对象进池不删除；reject 记 mention（手册 L619 / P8）。它们不是新类型候选。",
        "promoted_count": 0,
        "new_types_created": [],
        "anchors_used": ["R01", "R03", "R22", "R23", "R24"],
    }
    return review


def type_review_md(R: dict) -> str:
    o = ["# 第四步 · 类型边界审查（真实批次观测）", "",
         f"> 生成：{R['generated_at']}　·　本步 `promoted_count = {R['promoted_count']}`，未新增任何类型。", "",
         "## 1. 基线状态（如实区分两套配置）", "",
         f"- 全局 `active-types.json.active_system_id` = `{jval(R['global_active_system_id'])}`（未选）。",
         f"- 真实批次 `01-rules/batch.json.system_id` = `{R['batch_system_id']}`，判读输入 `decisions.json.baseline` 同为 kds-15。",
         f"- {R['baseline_status_note']}", "",
         "## 2. 类型覆盖", "",
         f"- 第一步 `kds-15` 注册 **{R['registered_type_count']} 类**；本批实际使用 **{R['used_type_count']} 类**。",
         f"- 未使用：{('、'.join('`'+x+'`' for x in R['unused_types']) or '无')}。{R['unused_note']}",
         f"- 注册表 `id = null` 但批次实际使用的中文类型：{('、'.join('`'+x+'`' for x in R['null_id_types_used_in_batch']) or '无')}。{R['null_id_note']}", "",
         "| 注册类型 | 英文 id（文档未写则为 null） | 本批是否使用 | 本批卡数 |", "|---|---|---|---:|"]
    used_set = {x["label_zh"] for x in R["used_types"]}
    for t in R["registered_types"]:
        zh = t["label_zh"]
        o.append(f"| {zh} | `{jval(t['id'])}` | {'是' if zh in used_set else '否'} | "
                 f"{R['unit_index_type_counts'].get(zh, 0)} |")
    o += ["", "## 3. P4 判定问（第一步注册表 ↔ 真实批次，逐字对照）", "",
          "手册 L48：「相邻类型用一个判定问题区分」。第一步 `kds-15.json` 的 15 类本就带 "
          "`question` 与 `admission_test`；批次 `catalog.jsonl` 的 `type_test` 是它的实际使用。"
          "下表逐字比对，本步只汇总、不改写、不新增。", "",
          "| 类型 | 注册表 question | 注册表 admission_test（原文） | 批次 type_test 一致 | 过准入对象数 |",
          "|---|---|---|---|---:|"]
    for q in R["p4_decision_questions_observed"]:
        o.append(f"| {q['label_zh']} | {q['registry_question']} | {q['registry_admission_test']} | "
                 f"{'是' if q['matches_registry_admission_test'] else '否'} | {q['admitted_objects']} |")
    o += ["", f"一致 {sum(1 for q in R['p4_decision_questions_observed'] if q['matches_registry_admission_test'])} "
          f"/ {len(R['p4_decision_questions_observed'])} 类。"
          "这说明本批的边界判定问沿用第一步注册表，第四步无需另造判定问；"
          "未使用的 4 类判定问仍在注册表中，本步不删除。"]
    o += ["", "## 4. 相邻类型边界观察（待 Agent 裁决，不写新判定问）", "",
          f"共 {R['adjacent_pair_count']} 组。左/右判定问与对象名均为真实产出的逐字值；"
          "「是否构成相邻类型、用一个什么问题区分」留空，须由 Agent 按 P4 语义裁决。", ""]
    for p in R["adjacent_type_pairs"]:
        o += [f"### {p['pair'][0]} ↔ {p['pair'][1]}", "",
              f"- 观察：{p['observation']}",
              f"- {p['pair'][0]} 判定问（原文）：{p['question_a_verbatim']}；真实对象：{('、'.join(p['real_objects_a']) or '无')}",
              f"- {p['pair'][1]} 判定问（原文）：{p['question_b_verbatim']}；真实对象：{('、'.join(p['real_objects_b']) or '无')}",
              f"- 单一区分判定问：`{jval(p['single_discriminating_question'])}`　·　状态：`{p['decision']}`", ""]
    o += ["## 5. Other 池 / mention（进池不删除）", "",
          f"- 分类账中 `pending` / `reject` 共 {len(R['other_pool_from_catalog'])} 项；"
          f"判读输入 `decisions.json.other` 共 {len(R['other_pool_from_decisions'])} 项。",
          f"- {R['other_pool_note']}", "",
          "| 对象 | 决定 | 理由（原文摘要） |", "|---|---|---|"]
    for x in R["other_pool_from_catalog"]:
        o.append(f"| {x['name']} | `{x['decision']}` | {(x.get('basis') or '')[:80]} |")
    o += ["", "---", "", "**未做的事**：没有新增类型、没有合并或删除类型、没有改写英文 id、"
          "没有替 P4 写判定问、没有改动既有知识元卡。机械 PASS 不等于语义成立（手册 L439、副本 state-honesty L23）。"]
    return "\n".join(o)


# ------------------------------------------------- 2. 门槛核算
def build_threshold_audit(I: dict, A: dict) -> dict:
    r = I["rel"]
    # --- 新类型 / 子类：Other 池对象是否构成「无法归类」
    cat_pending = [d for _, d in I["cat"] if d.get("decision") == "pending"]
    cat_reject = [d for _, d in I["cat"] if d.get("decision") == "reject"]
    unclassifiable = [d for d in cat_pending + cat_reject if not d.get("type")]
    new_type = {
        "threshold": A["R04"]["label"], "anchor": A["R04"]["source_ref"],
        "observed_pending": len(cat_pending), "observed_reject_mention": len(cat_reject),
        "objects_without_type": len(unclassifiable),
        "candidate_count": 0, "promoted_count": 0, "met": False,
        "verdict": "no_new_type_candidate",
        "reason": "pending / reject 对象是证据不足或仅提及（mention），不是『现有类型无法表达』；"
                  "且手册 L535 明令不得为单个案例新增类型。这批对象入 Other 池，不删除、可复活。",
        "catalog_ref": obs_at(r["cat"], 1, "decision", "admit"),
    }

    # --- 字段：观察批次卡的真实字段写法
    sample_unit = BATCH / "03-knowledge" / "units" / "buildings" / "china-pavilion-1925.md"
    unit_lines = D.get(D.rel_of(sample_unit)).lines
    field_obs = {
        "threshold": A["R05"]["label"], "anchor": A["R05"]["source_ref"],
        "observed": "真实批次卡使用中文内容分组（描述／知识主体／来源语境／关系）与 frontmatter 键，"
                    "未写出新的 ASCII 机器字段名；第一步 FieldSpec 也未登记这些中文分组。",
        "sample_ref": obs(D.rel_of(sample_unit), "## 知识主体", "section", "知识主体"),
        "candidate_count": 0, "promoted_count": 0, "met": False,
        "verdict": "no_field_candidate",
        "reason": "这是已有卡的表达格式，不是『某类对象反复缺少字段』的证据；"
                  "本步不把中文分组擅自转成机器字段名，也不新增字段。",
    }

    # --- 谓词：按真实表述分组 + 独立来源组
    groups: dict[str, dict] = {}
    for ln, row in I["relc"]:
        key = row.get("source_reading")
        g = groups.setdefault(key, {"count": 0, "source_ids": [], "lines": []})
        g["count"] += 1
        g["source_ids"].append(row.get("source_id"))
        g["lines"].append(ln)
    independence = {k: v.get("independence_group") for k, v in I["sreg"].items()}
    pred_rows = []
    for k, g in sorted(groups.items(), key=lambda kv: (-kv[1]["count"], kv[0])):
        ig = {independence.get(s) for s in g["source_ids"] if independence.get(s)}
        meets_count = g["count"] >= 5
        meets_sources = len(ig) >= 3
        pred_rows.append({
            "source_reading": k, "record_count": g["count"],
            "independence_groups": sorted(ig), "distinct_source_groups": len(ig),
            "meets_5_records": meets_count, "meets_3_sources": meets_sources,
            "threshold_met_for_reassessment": meets_count or meets_sources,
            "status": "reassessment_only" if (meets_count or meets_sources) else "accumulating",
            "promoted": False,
            "first_ref": obs_at(r["relc"], g["lines"][0], "source_reading", k),
            "independence_ref": obs(r["sreg"], '"independence_group": "book_AD01"',
                                    "independence_group", "book_AD01"),
        })
    reassess = [x for x in pred_rows if x["threshold_met_for_reassessment"]]
    # 工作台自己的结论（逐字）
    recheck_hits = [l.strip() for l in I["recheck_md"] if "| 设计 |" in l]
    # 第二步 selftest 谓词：不同语料，绝不合并计数
    s2p = next((p for p in I["step2"]["pools"] if p["gap_kind"] == "predicate_gaps"), {})
    predicate = {
        "threshold": A["R06"]["label"], "anchor": A["R06"]["source_ref"],
        "observed_relation_candidates": len(I["relc"]),
        "distinct_source_readings": len(pred_rows),
        "rows": pred_rows,
        "reassessment_rows": [x["source_reading"] for x in reassess],
        "workbench_recheck_line_verbatim": recheck_hits[0] if recheck_hits else None,
        "workbench_recheck_ref": (obs(r["recheck"], "| 设计 |", "row", "设计")
                                  if recheck_hits else None),
        "selftest_predicate_pool_count": s2p.get("count", 0),
        "selftest_pool_ref": obs(r["step2"], '"gap_kind": "predicate_gaps"', "gap_kind", "predicate_gaps"),
        "selftest_note": "第二步 selftest 的 18 个谓词来自 examples.md 回归夹具，与真实批次不是同一批语料，"
                         "独立性组不同；本步不合并计数、不借它凑门槛。",
        "promoted_count": 0, "verdict": "reassessment_only_no_promotion",
        "reason": "命中 L537 只表示『再评估』；谓词转正还需 Agent 逐条核对端点、方向、原文措辞与用户裁决。"
                  "副本 evolve-hierarchy L26 亦规定不得由数量阈值自动晋升。",
    }

    # --- 20 KU 增量发现触发状态
    admits = sum(1 for _, d in I["cat"] if d.get("decision") == "admit")
    discovery_gate = {
        "threshold": A["R16"]["label"], "anchor": A["R16"]["source_ref"],
        "admitted_units_in_batch": admits, "numeric_threshold": 20,
        "count_ge_20": admits >= 20,
        "triggered": False,
        "reason": "计数达到只是可观测量；手册 P7 / L817 要求纯语义推理，副本 evolve-hierarchy L26、L32 明确"
                  "不得由数量阈值自动晋升、脚本不得自动决定 placement。是否触发一次增量发现由 Agent 判定。",
        "anchors": [A["R02"]["source_ref"], A["R19"]["source_ref"],
                    A["B02"]["source_ref"], A["B04"]["source_ref"]],
        "catalog_ref": obs_at(r["cat"], 1, "decision", "admit"),
    }

    # --- 图示资产
    fig_kinds = Counter(d.get("kind") for _, d in I["fig"])
    unresolved = I["st"].get("unresolved_image_references", 0)
    located = I["st"].get("located_image_references", 0)
    captions = I["st"].get("caption_observations", 0)
    figure = {
        "threshold": A["R04"]["label"] + "；四套体系均未把示例图列为独立知识元类型（第一步 DIFF-REPORT 观测）",
        "anchor": A["R04"]["source_ref"],
        "figure_rows": len(I["fig"]), "figure_kinds": dict(fig_kinds),
        "caption_observations": captions, "located_image_references": located,
        "unresolved_image_references": unresolved,
        "status_ref": obs(r["st"], '"unresolved_image_references"',
                          "unresolved_image_references", unresolved),
        "classification": "asset_availability_gap_not_type_gap",
        "new_type_candidates": 0, "promoted_count": 0, "met": False,
        "reason": "161 条引用缺的是转写目录里的真实图片文件（0 个本地图像引用有对应文件），"
                  "属资产可用性与路径定位缺口，不是『现有类型/字段无法表达示例图』。"
                  "不为单个案例新增类型；继续按图示证据资产登记，不造图、不造路径、不造图注。",
    }

    # --- 第三步 B 类提案：未经授权不得进入裁决
    props = I["step3"]["proposals"]
    proposals = {
        "total": len(props),
        "states": dict(Counter(p.get("state") for p in props)),
        "applied": I["step3"].get("applied_count", 0),
        "apply_allowed": I["step3"].get("apply_allowed_count", 0),
        "admitted_to_step4_review": 0,
        "ref": obs(r["step3"], '"proposal_id": "P-01"', "proposal_id", "P-01"),
        "reason": "四步契约第 4 节规定：只有『门槛已达 + Agent 语义复核 + 用户采纳』的提案才进入审查；"
                  "当前 8 条全部未获授权、可授权 0 条，因此全部留在第三步，不进入本步裁决。",
        "anchors": [A["B09"]["source_ref"], A["B10"]["source_ref"], A["B11"]["source_ref"]],
    }

    return {
        "generated_at": stamp(),
        "scope": "五类门槛的机械核算。命中只表示可进入再评估，不等于转正、实施或建边。",
        "new_type": new_type, "field": field_obs, "predicate": predicate,
        "discovery_gate": discovery_gate, "figure_asset": figure,
        "step3_proposals": proposals,
        "total_promoted": 0,
        "total_new_types": 0, "total_new_fields": 0, "total_new_predicates": 0,
        "anchors_used": ["R04", "R05", "R06", "R16", "B02", "B04", "B09", "B10", "B11"],
    }


def threshold_md(T: dict) -> str:
    o = ["# 第四步 · 门槛核算（命中 ≠ 转正）", "",
         f"> 生成：{T['generated_at']}　·　本步晋升合计 **{T['total_promoted']}**："
         f"新类型 {T['total_new_types']} / 新字段 {T['total_new_fields']} / 新谓词 {T['total_new_predicates']}。", "",
         "## 1. 新类型 / 子类", "",
         f"- 门槛：{T['new_type']['threshold']}（手册 L{T['new_type']['anchor']['line']}）",
         f"- 观测：pending {T['new_type']['observed_pending']} 项、reject(mention) {T['new_type']['observed_reject_mention']} 项；"
         f"其中未标类型 {T['new_type']['objects_without_type']} 项。",
         f"- 结论：`{T['new_type']['verdict']}`，候选 0、晋升 0。{T['new_type']['reason']}", "",
         "## 2. 字段缺口", "",
         f"- 观测：{T['field']['observed']}",
         f"- 结论：`{T['field']['verdict']}`，候选 0、晋升 0。{T['field']['reason']}", "",
         "## 3. 谓词缺口（真实批次 11 条候选关系）", "",
         f"- 门槛：{T['predicate']['threshold']}（手册 L{T['predicate']['anchor']['line']}）",
         f"- 共 {T['predicate']['observed_relation_candidates']} 条候选、"
         f"{T['predicate']['distinct_source_readings']} 种原文表述。", "",
         "| 原文表述 | 条数 | 独立来源组数 | ≥5 条 | 跨 3 来源 | 状态 |", "|---|---:|---:|---|---|---|"]
    for x in T["predicate"]["rows"]:
        o.append(f"| {x['source_reading']} | {x['record_count']} | {x['distinct_source_groups']} | "
                 f"{'是' if x['meets_5_records'] else '否'} | {'是' if x['meets_3_sources'] else '否'} | "
                 f"`{x['status']}` |")
    o += ["", f"- 命中再评估线：{('、'.join('`'+x+'`' for x in T['predicate']['reassessment_rows']) or '无')}。",
          f"- 工作台原文结论：{T['predicate']['workbench_recheck_line_verbatim'] or '未找到'}",
          f"- **晋升 {T['predicate']['promoted_count']} 条**。{T['predicate']['reason']}",
          f"- {T['predicate']['selftest_note']}（第二步 selftest 谓词池 {T['predicate']['selftest_predicate_pool_count']} 项，不合并。）", "",
          "## 4. 增量发现触发（20 KU）", "",
          f"- 门槛：{T['discovery_gate']['threshold']}（手册 L{T['discovery_gate']['anchor']['line']}）",
          f"- 本批过准入 KU = {T['discovery_gate']['admitted_units_in_batch']}，"
          f"计数 ≥20 = `{jval(T['discovery_gate']['count_ge_20'])}`，"
          f"**实际触发 = `{jval(T['discovery_gate']['triggered'])}`**。",
          f"- {T['discovery_gate']['reason']}", "",
          "## 5. 示例图 / 图示资产", "",
          f"- 图示行 {T['figure_asset']['figure_rows']} 条，种类 "
          f"{('、'.join(f'{k}={v}' for k, v in T['figure_asset']['figure_kinds'].items()))}；"
          f"图注线索 {T['figure_asset']['caption_observations']} 条、"
          f"已定位本地图像 {T['figure_asset']['located_image_references']} 个、"
          f"未定位引用 {T['figure_asset']['unresolved_image_references']} 个。",
          f"- 归类：`{T['figure_asset']['classification']}`，新类型候选 0、晋升 0。",
          f"- {T['figure_asset']['reason']}", "",
          "## 6. 第三步 B 类提案", "",
          f"- 共 {T['step3_proposals']['total']} 条，状态分布 {T['step3_proposals']['states']}；"
          f"已实施 {T['step3_proposals']['applied']}、当前可授权 {T['step3_proposals']['apply_allowed']}。",
          f"- 进入本步审查 **{T['step3_proposals']['admitted_to_step4_review']} 条**。{T['step3_proposals']['reason']}", "",
          "---", "", "所有观测均带磁盘 `path + line + 逐字 quote + sha256`；校验器会逐条复现并重算计数。"]
    return "\n".join(o)


# ------------------------------------------------- 3. 缺口池
def build_pools(I: dict, A: dict, T: dict, R: dict) -> dict:
    r = I["rel"]
    entries = []

    def add(kind, name, origin, counted, threshold, anchor, extra=None):
        e = {
            "pool_id": f"BP-{len(entries)+1:03d}", "gap_kind": kind, "name": name,
            "origin": origin, "status": "in_pool", "counted_toward_threshold": counted,
            "threshold": threshold, "threshold_anchor": anchor,
            "lifecycle": {"state": "active", "superseded_by": None, "revived_from": None,
                          "deletable": False, "anchor": A["R15"]["source_ref"]},
            "promoted": False, "decision": "pending_agent_review",
        }
        if extra:
            e.update(extra)
        entries.append(e)

    for x in T["predicate"]["rows"]:
        add("predicate", x["source_reading"], "real_batch_ArtDeco-KU", True,
            A["R06"]["label"], A["R06"]["source_ref"],
            {"record_count": x["record_count"], "distinct_source_groups": x["distinct_source_groups"],
             "reassessment_only": x["threshold_met_for_reassessment"], "first_ref": x["first_ref"]})
    s2 = I["step2"]["pools"]
    s2_pred = next((p for p in s2 if p["gap_kind"] == "predicate_gaps"), {})
    add("predicate", "第二步 selftest 谓词池（18 项，整体不合并）", "selftest_corpus_examples.md", False,
        A["R06"]["label"], A["R06"]["source_ref"],
        {"record_count": s2_pred.get("count", 0),
         "ref": obs(r["step2"], '"gap_kind": "predicate_gaps"', "gap_kind", "predicate_gaps"),
         "note": "回归夹具，独立性组与真实批次不同；只入池留痕，不计入门槛。"})
    s2_type = next((p for p in s2 if p["gap_kind"] == "unmapped_types"), {})
    add("new_type", f"第二步 selftest 类型覆盖差异（{s2_type.get('count', 0)} 项）",
        "selftest_corpus_examples.md", False, A["R04"]["label"], A["R04"]["source_ref"],
        {"ref": obs(r["step2"], '"gap_kind": "unmapped_types"', "gap_kind", "unmapped_types"),
         "note": "四套体系并列差异，不是真实批次里无法归类对象；不新增类型。"})
    for p in R["adjacent_type_pairs"]:
        add("boundary_pair", " ↔ ".join(p["pair"]), "real_batch_ArtDeco-KU", False,
            A["R01"]["label"], A["R01"]["source_ref"],
            {"observation": p["observation"], "needs_agent_decision": True,
             "single_discriminating_question": None})
    for x in R["other_pool_from_catalog"]:
        add("other_pool", x["name"], "real_batch_ArtDeco-KU", False,
            A["R24"]["label"], A["R24"]["source_ref"],
            {"catalog_decision": x["decision"], "ref": x["source_ref"],
             "note": "进池、不删除、可复活；reject 记 mention。"})
    add("figure_asset", "未定位图像引用（161 条）", "real_batch_ArtDeco-KU", False,
        A["R04"]["label"], A["R04"]["source_ref"],
        {"unresolved": T["figure_asset"]["unresolved_image_references"],
         "located": T["figure_asset"]["located_image_references"],
         "ref": T["figure_asset"]["status_ref"],
         "note": "资产可用性缺口；不造图、不造路径、不新增类型。"})
    add("field", "中文内容分组 vs 机器字段名（观察项）", "real_batch_ArtDeco-KU", False,
        A["R05"]["label"], A["R05"]["source_ref"],
        {"ref": T["field"]["sample_ref"], "note": "只是格式观察，不是缺字段证据。"})
    for p in I["step3"]["proposals"]:
        add("workflow_proposal", f"{p['proposal_id']} {p['title']}", "step3_B_proposals", False,
            "第三步 8.5 门槛 + Agent 复核 + 用户显式授权", A["B09"]["source_ref"],
            {"proposal_state": p["state"], "note": "未获授权，留在第三步，不进入本步裁决。"})

    by_kind = Counter(e["gap_kind"] for e in entries)
    return {
        "generated_at": stamp(),
        "policy": "进池、不删除、可复活；superseded 替代而非抹除；本步 0 晋升。",
        "policy_anchors": [A["R03"]["source_ref"], A["R07"]["source_ref"],
                           A["R08"]["source_ref"], A["R15"]["source_ref"]],
        "entry_count": len(entries), "by_kind": dict(by_kind),
        "promoted_count": sum(1 for e in entries if e["promoted"]),
        "deleted_count": 0,
        "entries": entries,
    }


def pools_md(P: dict) -> str:
    o = ["# 第四步 · 边界缺口池", "",
         f"> 生成：{P['generated_at']}　·　共 {P['entry_count']} 条，"
         f"晋升 {P['promoted_count']} 条、删除 {P['deleted_count']} 条。", "",
         P["policy"] + "（手册 L52 / L538 / L539 / L555）", "",
         "| ID | 缺口类 | 名称 | 来源 | 计入门槛 | 状态 |", "|---|---|---|---|---|---|"]
    for e in P["entries"]:
        o.append(f"| `{e['pool_id']}` | {e['gap_kind']} | {e['name'][:56]} | {e['origin']} | "
                 f"{'是' if e['counted_toward_threshold'] else '否'} | `{e['status']}` |")
    o += ["", "## 按类统计", ""]
    for k, v in sorted(P["by_kind"].items(), key=lambda kv: -kv[1]):
        o.append(f"- `{k}`：{v} 条")
    o += ["", "## 生命周期字段", "",
          "每条都带 `lifecycle { state, superseded_by, revived_from, deletable:false }`；"
          "后续若出现替代关系，写 `superseded_by` 而不是删除条目。", "",
          "## 明确未做", "",
          "- 没有把 selftest 语料与真实批次的计数合并；",
          "- 没有把第三步未授权提案当作已裁决输入；",
          "- 没有为 161 条图像引用新增类型或伪造本地路径；",
          "- 没有替 P4 相邻类型写判定问（值为 null，待 Agent 裁决）。"]
    return "\n".join(o)


# ------------------------------------------------- 4. 知识发现状态
def build_discovery(I: dict, A: dict, T: dict) -> dict:
    layers = [
        {"level": 1, "name": "Domain", "criterion": A["R13"]["label"], "anchor": A["R13"]["source_ref"]},
        {"level": 2, "name": "Dimension", "criterion": A["R12"]["label"], "anchor": A["R12"]["source_ref"]},
        {"level": 3, "name": "Theme", "criterion": A["R11"]["label"], "anchor": A["R11"]["source_ref"]},
        {"level": 4, "name": "Topic", "criterion": A["R10"]["label"], "anchor": A["R10"]["source_ref"]},
        {"level": 5, "name": "KU", "criterion": A["R09"]["label"], "anchor": A["R09"]["source_ref"]},
    ]
    pending_rel = sum(1 for _, d in I["relc"] if d.get("verdict") == "pending")
    graph = {
        "status": "NOT_READY",
        "why": "图谱是派生层：必须先有正式 relations.json 与已裁决的结构层级。"
               "本批 11 条关系仍是候选（pending），结构节点 0 个，KU 没有 Topic membership。"
               "此时渲染图谱只会造边、造节点或为布局推断归属。",
        "observed": {
            "ku_cards": len(I["idx"]),
            "relation_candidates": len(I["relc"]),
            "relation_candidates_pending": pending_rel,
            "formal_relations": 0,
            "structure_nodes": 0,
            "ku_with_topic_membership": 0,
            "relation_candidate_ref": obs_at(I["rel"]["relc"], 1, "verdict", "pending"),
        },
        "hard_rules": [
            "手册 L184：_relation_reviews.jsonl 门禁通过后才导出 relations.json / graph.html。",
            "手册 L114：graph.json / graph.html 是派生数据，不是权威数据。",
            "手册 L652：索引、图谱、结构索引与数据必须一致。",
            "副本 knowledge-graph L66：缺失 Theme 或 Topic membership 的 KU 必须显示为待组织状态，不得为布局效果推断正式归属。",
            "副本 knowledge-graph L30：图谱数据来自 KU + 正式层级 + 权威 relation index。",
        ],
        "anchors": [A["G01"]["source_ref"], A["G02"]["source_ref"],
                    A["G03"]["source_ref"], A["G04"]["source_ref"],
                    A["B13"]["source_ref"], A["B14"]["source_ref"]],
        "future": "正式关系通过门禁、且结构层级经 Agent 语义裁决与用户确认后，"
                  "按手册 L523 的 graph.py 重建；随后按 L652 检查索引、图谱、结构索引一致。",
        "note": "本步不生成任何图谱节点、边或 HTML，也不推断 KU 的层级归属。",
    }
    return {
        "generated_at": stamp(),
        "triggered": False,
        "graph_readiness": graph,
        "numeric_gate": T["discovery_gate"],
        "layers": layers,
        "nodes_created": {"topic": 0, "theme": 0, "dimension": 0, "domain": 0},
        "ku_count_observed": len(I["idx"]),
        "ku_index_ref": obs(I["rel"]["idx"], '"ku_id": "units/persons/liu-jipiao"',
                            "ku_id", "units/persons/liu-jipiao"),
        "structure_nodes_from_step1": len(I["kds"].get("structure_nodes", [])),
        "deprecated_types_from_step1": len(I["kds"].get("deprecated_types", [])),
        "separation_note": "结构节点（domain/dimension/theme/topic）、claim、废弃类型不混入知识元类型；"
                           "副本 build-hierarchy L24 规定 cluster 只作发现候选、不是结构节点。",
        "separation_anchors": [A["B06"]["source_ref"], A["B07"]["source_ref"]],
        "why_not_triggered": [
            "手册 P7 / L817：知识发现靠纯语义推理，不用聚类算法；本步不生成任何 Topic/Theme/Dimension/Domain 节点。",
            "手册 L553 / L818 / L819：多对多网状、不写死层级、不预设；失去支撑进休眠池，不删除。",
            "副本 evolve-hierarchy L26 / L32：不得由数量阈值自动晋升；脚本不得自动决定 placement。",
            "副本 build-hierarchy L13：层级是可演化的解释结构，不是自动分类结果。",
            "副本 system-review L40 / L73：用户确认采纳后才路由升级；未经确认不得记为 implemented。",
        ],
        "anchors": [A["R02"]["source_ref"], A["R14"]["source_ref"], A["R19"]["source_ref"],
                    A["R20"]["source_ref"], A["R21"]["source_ref"], A["B01"]["source_ref"],
                    A["B03"]["source_ref"], A["B05"]["source_ref"], A["B08"]["source_ref"]],
        "unverified": "本步不判研究问题、不判 KU 归属、不判共现稳定性；这些是 Agent 的语义工作。",
    }


def discovery_md(S: dict) -> str:
    o = ["# 第四步 · 知识发现状态", "",
         f"> 生成：{S['generated_at']}　·　**触发 = `{jval(S['triggered'])}`**；"
         f"新建节点 Topic {S['nodes_created']['topic']} / Theme {S['nodes_created']['theme']} / "
         f"Dimension {S['nodes_created']['dimension']} / Domain {S['nodes_created']['domain']}。", "",
         "## 五层成立门槛（全部摘自手册 L547–551）", "",
         "| 层 | 名称 | 成立门槛（原文） | 出处 |", "|---:|---|---|---|"]
    for l in S["layers"]:
        o.append(f"| {l['level']} | {l['name']} | {l['anchor']['quote']} | "
                 f"`{l['anchor']['path']}` L{l['anchor']['line']} |")
    o += ["", "## 计数观察 vs 实际触发", "",
          f"- 真实批次过准入 KU = {S['numeric_gate']['admitted_units_in_batch']}；"
          f"索引内 KU = {S['ku_count_observed']}；数值门槛 20，计数达到 = "
          f"`{jval(S['numeric_gate']['count_ge_20'])}`。",
          f"- 但 `triggered = {jval(S['triggered'])}`。{S['numeric_gate']['reason']}", "",
          "## 为什么没有生成结构", ""]
    for x in S["why_not_triggered"]:
        o.append(f"- {x}")
    o += ["", f"## 层间隔离", "", S["separation_note"],
          f"第一步注册表里结构节点 {S['structure_nodes_from_step1']} 条、废弃类型 "
          f"{S['deprecated_types_from_step1']} 条，均不混作知识元类型。", "",
          "## 知识图谱就绪状态", "",
          f"**`{S['graph_readiness']['status']}`**。{S['graph_readiness']['why']}", "",
          "| 观测项 | 值 |", "|---|---|"]
    for k, v in S["graph_readiness"]["observed"].items():
        if k != "relation_candidate_ref":
            o.append(f"| `{k}` | {v} |")
    o += ["", "硬规则：", ""]
    for x in S["graph_readiness"]["hard_rules"]:
        o.append(f"- {x}")
    o += ["", f"- 将来：{S['graph_readiness']['future']}",
          f"- {S['graph_readiness']['note']}", "",
          "## 未校验", "", S["unverified"]]
    return "\n".join(o)


# ------------------------------------------------- 5. 章→节→小节覆盖台账
def scan_book_chapters(book_root: str) -> tuple[list[dict], list[str]]:
    """按实源工作流 workflow.py L186–193 的真实结构扫描章节；返回 (章节行, 诊断)。"""
    base = Path(book_root).expanduser()
    rows, notes = [], []
    if not base.is_dir():
        return rows, [f"book_root 目录不存在：{book_root}"]
    vols = sorted(base.glob("*_解析结果"))
    chapters = []
    for vol in vols:
        for path in sorted(vol.glob("*/full.md")):
            m = CHAPTER_DIR.search(path.parent.name)
            if m:
                chapters.append((m.group(1), vol.name, path))
    if not chapters:
        return rows, [f"{book_root} 下未发现符合「*_解析结果/第N章/full.md」的章节文件"]
    chapters.sort(key=lambda x: (x[1], int(x[0]) if x[0].isdigit() else 9999, x[0]))

    for num, vol, path in chapters:
        rel = D.rel_of(path)
        doc = D.get(rel)
        stack: dict[int, str] = {}
        cur_node = None
        for ln, raw in enumerate(doc.lines, 1):
            m = HEADING.match(raw.strip())
            if not m:
                continue
            level, name = len(m.group(1)), m.group(2).strip()
            if not name:
                continue
            stack = {k: v for k, v in stack.items() if k < level}
            stack[level] = name
            path_titles = [stack[k] for k in sorted(stack)]
            node = {
                "volume": vol, "chapter": f"第{num}章", "chapter_dir": path.parent.name,
                "section": " › ".join(path_titles[:-1]) or "（章首）",
                "subsection": name,
                "heading_path": path_titles,
                "start_line": ln,
                "source_ref": doc.ref(ln, "heading", name),
            }
            if cur_node:
                cur_node["end_line"] = ln - 1
            rows.append(node)
            cur_node = node
        if cur_node:
            cur_node["end_line"] = len(doc.lines)
    return rows, notes


CHAP_TOC = re.compile(r"^第\s*([0-9一二三四五六七八九十]+)\s*章\s*(.+)$")
PREFACE_TOC = re.compile(r"^序\s+(.+)$")
TAIL_TOC = re.compile(r"^(结语|后记|参考文献|人名索引|插图索引)\s*(.*)$")
SEC_TOC = re.compile(r"^([一二三四五六七八九十]+)、\s*(.+)$")
SUBCN_TOC = re.compile(r"^（([一二三四五六七八九十]+)）\s*(.+)$")
SUBNUM_TOC = re.compile(r"^(\d+)\.\s*(.+)$")
SUBPAREN_TOC = re.compile(r"^\((\d+)\)\s*(.+)$")
PAGE_TOC = re.compile(r"(?:……|…|\.\.\.)\s*([0-9IVX]+)\s*$")


def parse_book_toc(I: dict, A: dict, r: dict) -> tuple[list[dict], dict]:
    """从真实存在的 ADBook-KU/02-sources/ADB03.md 中文目录解析章→节→小节。

    只登记目录逐字写出的标题、页码与真实行号；不推断、不合并换行续行、不预填任何提取结果。
    """
    doc = D.get(r["adbook_toc"])
    sc = I["adbook_cfg"]["source_context"]
    # 章 → 转写文件的映射依据：batch.json.source_context 里对各 ADB 文件的真实描述
    chap_file = {
        "序": "ADB02", "1": "ADB04", "2": "ADB05", "3": "ADB06",
        "4": "ADB07", "5": "ADB08", "结语": "ADB09",
        "后记": "ADB10", "参考文献": "ADB10", "人名索引": "ADB10", "插图索引": "ADB10",
    }
    mapping_refs = {k: obs(r["adbook_cfg"], f'"{k}":', "source_context", v)
                     for k, v in sc.items()}
    rows: list[dict] = []
    cur_chap, cur_chap_no, cur_sec = "（卷首）", None, "（无）"

    for ln, raw in enumerate(doc.lines, 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        pm = PAGE_TOC.search(text)
        page = pm.group(1) if pm else None
        clean = PAGE_TOC.sub("", text).strip()
        level, label = None, clean

        m = CHAP_TOC.match(text)
        if m:
            level, cur_chap_no = 1, m.group(1)
            cur_chap = PAGE_TOC.sub("", m.group(2)).strip()
            cur_sec, label = "（无）", cur_chap
        elif PREFACE_TOC.match(text):
            level, cur_chap_no = 1, "序"
            cur_chap, cur_sec, label = clean, "（无）", clean
        else:
            m = TAIL_TOC.match(text)
            if m:
                level, cur_chap_no = 1, m.group(1)
                cur_chap, cur_sec, label = clean, "（无）", clean
            else:
                m = SEC_TOC.match(text)
                if m:
                    level, cur_sec, label = 2, clean, clean
                else:
                    m = SUBCN_TOC.match(text) or SUBNUM_TOC.match(text)
                    if m:
                        level, label = 3, clean
                    else:
                        m = SUBPAREN_TOC.match(text)
                        if m:
                            level, label = 4, clean
        if level is None:
            continue  # 目录换行续行等：不擅自拼接成标题

        key = chap_file.get(cur_chap_no)
        rows.append({
            "book": "《装饰艺术运动》", "is_world_design_history": False,
            "chapter": cur_chap, "chapter_no": cur_chap_no,
            "section": cur_sec if level >= 2 else "（章首）",
            "subsection": label, "toc_level": level,
            "toc_line": ln, "toc_page": page, "toc_quote": text,
            "chapter_file": (key + ".md") if key else None,
            "chapter_file_basis": sc.get(key) if key else None,
            "chapter_file_ref": mapping_refs.get(key) if key else None,
            "source_ref": doc.ref(ln, "toc", text),
            "knowledge_units": "未提取", "knowledge_relations": "未提取",
            "figure_evidence": "未提取", "review_status": "pending",
            "note": "标题与页码逐字来自真实目录；三类提取须由 Agent 逐小节精读后据原文登记，不预填、不编造。",
        })
    for i, row in enumerate(rows):
        nxt = rows[i + 1]["toc_level"] if i + 1 < len(rows) else 0
        row["is_leaf"] = nxt <= row["toc_level"]

    meta = {
        "toc_path": r["adbook_toc"],
        "toc_ref": obs(r["adbook_toc"], "## 目录", "toc_title", "目录"),
        "book_title": I["adbook_cfg"]["book"]["title_zh"],
        "book_ref": obs(r["adbook_cfg"], '"title_zh"', "title_zh",
                        I["adbook_cfg"]["book"]["title_zh"]),
        "batch_stage": I["adbook_cfg"]["stage"],
        "batch_stage_ref": obs(r["adbook_cfg"], '"stage"', "stage", I["adbook_cfg"]["stage"]),
        "no_units": I["adbook_cfg"]["no_units"],
        "no_units_ref": obs(r["adbook_cfg"], '"no_units"', "no_units", I["adbook_cfg"]["no_units"]),
        "declared_figures": I["adbook_cfg"]["book"]["figures"],
        "declared_figures_ref": obs(r["adbook_cfg"], '"figures"', "figures",
                                   I["adbook_cfg"]["book"]["figures"]),
        "type_adaptation_report": r["adbook_adapt"],
        "type_adaptation_ref": obs(r["adbook_adapt"], "# 《装饰艺术运动》知识元类型适配",
                                    "heading", "第一步"),
        "row_count": len(rows),
        "leaf_count": sum(1 for x in rows if x["is_leaf"]),
        "chapter_count": sum(1 for x in rows if x["toc_level"] == 1),
        "mapping_refs": list(mapping_refs.values()),
        "reading_anchors": [A["R17"]["source_ref"], A["R18"]["source_ref"]],
        "note": "这是另一本真实存在、已按原书体例切分的书；《世界设计史》章节仍未交付。"
                "本批只完成第一步类型适配（no_units=true、未建卡），所以三类提取全部为「未提取」。",
    }
    return rows, meta


def build_chapter_coverage(I: dict, A: dict) -> dict:
    r = I["rel"]
    book_root = I["lcfg"].get("book_root")
    inv = I["inv"]
    pdf_count = inv.get("file_count", 0)
    sample_segments = len(I["sec"])
    sample_docs = len(I["man"])

    diagnostics = []
    wdh_rows: list[dict] = []
    if book_root:
        wdh_rows, notes = scan_book_chapters(book_root)
        diagnostics += notes
    else:
        diagnostics.append("配置.json 的 book_root 为 null（未接入《世界设计史》图书章节）。")
    if not wdh_rows:
        diagnostics.append(f"sources/chapter-inventory.json 的 file_count = {pdf_count}（无章节 PDF）。")
    for x in wdh_rows:
        x["book"] = "《世界设计史》"
        x["is_world_design_history"] = True
        x["knowledge_units"] = "未提取"
        x["knowledge_relations"] = "未提取"
        x["figure_evidence"] = "未提取"
        x["review_status"] = "pending"
        x["note"] = "章节到位后按同一粒度逐小节精读；三类内容均须来自该小节原文，不预填、不编造。"

    adbook_rows, toc_meta = parse_book_toc(I, A, r)
    rows = list(adbook_rows) + list(wdh_rows)
    wdh_status = "READY" if wdh_rows else "NO_INPUT"
    status = "STRUCTURE_ONLY_ADBOOK" if adbook_rows else wdh_status
    return {
        "generated_at": stamp(),
        "status": status,
        "world_design_history_status": wdh_status,
        "world_design_history_rows": len(wdh_rows),
        "adbook_toc": toc_meta,
        "generated_at": stamp(),
        "status": status,
        "book_root": book_root,
        "book_root_ref": obs(r["lcfg"], '"book_root"', "book_root", book_root),
        "chapter_pdf_count": pdf_count,
        "chapter_inventory_ref": obs(r["inv"], '"file_count"', "file_count", pdf_count),
        "row_count": len(rows),
        "rows": rows,
        "diagnostics": diagnostics,
        "reading_standard": {
            "granularity": "章 → 节 → 小节；每个最细小节各一行、各精读一次",
            "per_subsection_outputs": ["知识元", "知识关系", "示例图"],
            "whole_book": "全书所有章节使用同一粒度，逐小节可核对，不得漏节",
            "no_fabrication": "来源没说的不写；未知写未核/未载/不适用；引文逐字；图不存在不造图注",
            "anchors": [A["R17"]["source_ref"], A["R18"]["source_ref"]],
            "user_hard_constraints": list(I["baseline"].get("user_requirements", [])),
        },
        "existing_real_sample": {
            "is_chapter_coverage": False,
            "kind": "20 篇论文逐段阅读台账（真实、已执行）",
            "segments": sample_segments, "documents": sample_docs,
            "lines": I["st"].get("lines", 0),
            "segments_ref": obs_at(r["sec"], 1, "doc", "AD01"),
            "status_ref": obs(r["st"], '"segments"', "segments", sample_segments),
            "note": "这是论文逐段精读的真实样板（339 段），不是《世界设计史》章节覆盖。"
                    "README 明写本批『未做逐小节穷尽提取』；本步不把它冒充章节台账。",
        },
        "access_spec": {
            "directory": "BOOK_ROOT/*_解析结果/第N章/full.md",
            "pdf_crosscheck": "BOOK_ROOT/*_章节切分/*.pdf",
            "source": "实源工作流 workflow.py L186–193（真实实现）",
            "command": "把 配置.json 的 book_root 指向图书根目录，再运行 "
                       "python -X utf8 04-boundary/scripts/adapt_boundary.py --mode chapters",
            "step2_chapter_example": "《世界设计史》第 2 章「美索不达米亚」这类小节：该章下每一个最细小节各生成一行，"
                                     "逐行登记知识元、知识关系、示例图三类提取，不合并、不跳节。"
                                     "同一生成器已用真实目录 ADB03.md 生成了《装饰艺术运动》的逐章逐节台账，可作为粒度样板。",
        },
        "blockers": (["《世界设计史》book_root 未配置", "《世界设计史》章节 PDF 未交付"]
                     if wdh_status == "NO_INPUT" else []),
    }


def coverage_md(C: dict) -> str:
    t = C["adbook_toc"]
    o = ["# 第四步 · 章 → 节 → 小节 精读覆盖台账", "",
         f"> 生成：{C['generated_at']}　·　状态 **`{C['status']}`**　·　台账 **{C['row_count']} 行**"
         f"（最细小节 {t['leaf_count']} 行）。", "",
         "## 1. 两本书分别说清楚", "",
         f"**① 《世界设计史》：`{C['world_design_history_status']}`、{C['world_design_history_rows']} 行。**",
         f"- `book_root` = `{jval(C['book_root'])}`；章节 PDF 登记数 = {C['chapter_pdf_count']}。",
         "- 章节未交付时不生成任何章名、节名或小节名；「美索不达米亚」只作为用户给出的粒度示例，不是已提取的小节。", "",
         f"**② {t['book_title']}（另一本真实存在的书）：`STRUCTURE_ONLY`、{t['row_count']} 行。**",
         f"- 来源：`{t['toc_path']}` 的真实中文目录（逐字标题 + 页码 + 真实行号）；"
         f"共 {t['chapter_count']} 个章层条目、{t['leaf_count']} 个最细小节。",
         f"- 批次阶段：`{t['batch_stage']}`，`no_units = {jval(t['no_units'])}`，"
         f"原书声明图注 {t['declared_figures']} 条；类型适配报告 `{t['type_adaptation_report']}`。",
         f"- **这本书只做完第一步类型适配、尚未建卡**，所以三类提取列全部为「未提取」。",
         f"- {t['note']}", ""]
    for d in C["diagnostics"]:
        o.append(f"- 诊断：{d}")
    o += ["", "## 2. 逐小节精读标准（用户硬约束 U1–U5）", "",
          f"- 粒度：{C['reading_standard']['granularity']}",
          f"- 每小节三类产出：{('、'.join(C['reading_standard']['per_subsection_outputs']))}",
          f"- 全书：{C['reading_standard']['whole_book']}",
          f"- 不编造：{C['reading_standard']['no_fabrication']}",
          f"- 规范锚点：手册 L{C['reading_standard']['anchors'][0]['line']}（按章节切分 full.md）、"
          f"L{C['reading_standard']['anchors'][1]['line']}（逐段读）。", "",
          "**第三步基线里的用户硬约束（逐条来自 `workflow-baseline.json`）：**", ""]
    for u in C["reading_standard"]["user_hard_constraints"]:
        o.append(f"- `{u.get('req_id')}` {u.get('text')}（来源标记：`{u.get('origin')}`）")
    o += ["", "## 3. 逐小节台账（标题逐字来自真实目录，提取列一律未填）", "",
          "| 书 | 章 | 节 | 小节 | 目录页 | 目录行 | 转写文件 | 知识元 | 关系 | 示例图 | 状态 |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in C["rows"]:
        loc = x.get("toc_line") or x.get("start_line") or "—"
        o.append(f"| {x.get('book','—')} | {str(x.get('chapter',''))[:26]} | "
                 f"{str(x.get('section',''))[:26]} | {str(x.get('subsection',''))[:34]} | "
                 f"{x.get('toc_page') or '—'} | L{loc} | {x.get('chapter_file') or '—'} | "
                 f"{x['knowledge_units']} | {x['knowledge_relations']} | "
                 f"{x['figure_evidence']} | `{x['review_status']}` |")
    s = C["existing_real_sample"]
    o += ["", "## 4. 已有的真实逐段样例（论文批次，不是章节覆盖）", "",
          f"- {s['kind']}：{s['documents']} 篇 / {s['segments']} 段 / {s['lines']} 行。",
          f"- {s['note']}", "",
          "## 5. 《世界设计史》章节一到如何接入", "",
          f"- 目录结构：`{C['access_spec']['directory']}`；原本对照：`{C['access_spec']['pdf_crosscheck']}`。",
          f"- 依据：{C['access_spec']['source']}。",
          f"- 命令：`{C['access_spec']['command']}`",
          f"- {C['access_spec']['step2_chapter_example']}", "",
          "## 6. 阻塞项", ""]
    o += [f"- {b}" for b in C["blockers"]] if C["blockers"] else ["- 无。"]
    return "\n".join(o)


# ------------------------------------------------- 6. 闭环
def build_closure(I: dict, A: dict, T: dict) -> dict:
    return {
        "generated_at": stamp(),
        "decisions_made_by_user": 0,
        "registry_changes": [],
        "closure_required": False,
        "reason": "本步 0 晋升、0 新类型/字段/谓词、0 结构节点；没有任何裁决改动 01-types/registry。"
                  "因此无需、也不应该回到第一步重跑适配。",
        "future_command": "若用户显式裁决并改动类型注册表，再运行："
                          "python -X utf8 01-types/scripts/adapt_types.py && "
                          "python -X utf8 01-types/scripts/validate_types.py，"
                          "随后重跑第二/三/四步校验形成闭环。",
        "anchors": [A["B09"]["source_ref"], A["B10"]["source_ref"], A["B12"]["source_ref"]],
        "step3_proposals_applied": I["step3"].get("applied_count", 0),
        "total_promoted": T["total_promoted"],
    }


def closure_md(C: dict) -> str:
    o = ["# 第四步 · 闭环状态", "",
         f"> 生成：{C['generated_at']}　·　`closure_required = {jval(C['closure_required'])}`", "",
         f"- 用户裁决数 {C['decisions_made_by_user']}；注册表改动 {len(C['registry_changes'])} 项；"
         f"本步晋升 {C['total_promoted']} 条；第三步提案已实施 {C['step3_proposals_applied']} 条。",
         f"- {C['reason']}", "",
         "## 将来触发闭环时", "", f"- {C['future_command']}", "",
         "依据：副本 system-review L40（用户确认采纳后才路由）、L73（未经确认不得记为 implemented）、"
         "apply-gates L14（机械覆盖检查不能替代语义裁决）。"]
    return "\n".join(o)


# ------------------------------------------------- main
def write_all(A: dict, I: dict) -> dict:
    R = build_type_review(I, A)
    T = build_threshold_audit(I, A)
    P = build_pools(I, A, T, R)
    S = build_discovery(I, A, T)
    C = build_chapter_coverage(I, A)
    K = build_closure(I, A, T)

    dump(REVIEWS / "type-boundary-review.json", R)
    md(REVIEWS / "TYPE-BOUNDARY-REVIEW.md", type_review_md(R))
    dump(REVIEWS / "threshold-audit.json", T)
    md(REVIEWS / "THRESHOLD-AUDIT.md", threshold_md(T))
    dump(POOLS / "BOUNDARY-POOLS.json", P)
    md(POOLS / "BOUNDARY-POOLS.md", pools_md(P))
    dump(DISC / "DISCOVERY-STATE.json", S)
    md(DISC / "DISCOVERY-STATE.md", discovery_md(S))
    dump(CHAP / "CHAPTER-COVERAGE.json", C)
    md(CHAP / "CHAPTER-COVERAGE.md", coverage_md(C))
    dump(REPORTS / "closure.json", K)
    md(REPORTS / "CLOSURE.md", closure_md(K))

    status = {
        "generated_at": stamp(), "stage": "4-of-4", "mode": "run",
        "anchors_resolved": len(A),
        "observed_inputs": len(jload(CONFIG)["observed_inputs"]["paths"]),
        "registered_types": R["registered_type_count"], "used_types": R["used_type_count"],
        "unused_types": len(R["unused_types"]),
        "p4_questions_observed": len(R["p4_decision_questions_observed"]),
        "adjacent_pairs_pending": R["adjacent_pair_count"],
        "pool_entries": P["entry_count"], "promoted_count": T["total_promoted"],
        "discovery_triggered": S["triggered"], "structure_nodes_created": 0,
        "chapter_coverage_status": C["status"], "chapter_rows": C["row_count"],
        "real_batch": {"documents": len(I["man"]), "segments": len(I["sec"]),
                       "units": len(I["idx"]), "catalog_rows": len(I["cat"]),
                       "relation_candidates": len(I["relc"]), "figure_rows": len(I["fig"])},
        "closure_required": K["closure_required"],
        "note": "本步是真实批次观测与机械核算，不是语义裁决；未改动任何源文件、前三步注册表或既有知识卡。",
    }
    dump(REPORTS / "run-status.json", status)
    return status


def main() -> int:
    ap = argparse.ArgumentParser(description="my-agent 第四步：边界审查与发现")
    ap.add_argument("--mode", choices=["run", "chapters", "anchors", "close-loop", "papers", "papers-check"], default="run")
    args = ap.parse_args()
    if args.mode in {"papers", "papers-check"}:
        batch = Path(__file__).resolve().parents[1] / "batches" / "ArtDeco-精读"
        command = [sys.executable, "-B", "-X", "utf8", str(batch / "复核批次.py")]
        if args.mode == "papers-check":
            command.append("--check")
        return subprocess.run(command).returncode

    try:
        A = resolve_anchors()
        if args.mode == "anchors":
            for k, v in A.items():
                print(f"{k:4s} L{v['source_ref']['line']:<5d} {v['label']}")
            print(f"\n{len(A)} anchors resolved OK")
            return 0
        I = load_inputs()
        if args.mode == "close-loop":
            K = build_closure(I, A, {"total_promoted": 0})
            print("CLOSE-LOOP DENIED:", K["reason"])
            print("future:", K["future_command"])
            return 0
        if args.mode == "chapters":
            C = build_chapter_coverage(I, A)
            dump(CHAP / "CHAPTER-COVERAGE.json", C)
            md(CHAP / "CHAPTER-COVERAGE.md", coverage_md(C))
            print(f"chapters: {C['status']}, rows={C['row_count']}")
            for d in C["diagnostics"]:
                print("  -", d)
            return 0
        s = write_all(A, I)
        print(json.dumps({
            "status": "OK", "anchors": s["anchors_resolved"],
            "registered/used types": f"{s['registered_types']}/{s['used_types']}",
            "P4 questions": s["p4_questions_observed"],
            "adjacent pairs pending": s["adjacent_pairs_pending"],
            "pool entries": s["pool_entries"], "promoted": s["promoted_count"],
            "discovery triggered": s["discovery_triggered"],
            "chapter coverage": f"{s['chapter_coverage_status']} / {s['chapter_rows']} rows",
            "real batch": s["real_batch"],
        }, ensure_ascii=False, indent=2))
        return 0
    except (FileNotFoundError, ValueError, KeyError, json.JSONDecodeError) as e:
        print("FATAL:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
