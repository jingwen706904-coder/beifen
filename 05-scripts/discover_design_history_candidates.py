"""Discover literal object, relation and figure candidates without building cards."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


BATCH = Path(__file__).resolve().parents[1]
MANIFEST = BATCH / "02-sources" / "design-history-16" / "source-manifest.json"
OUT = BATCH / "03-knowledge" / "candidates" / "design-history-16"
REPORT = BATCH / "04-processing" / "reports" / "design-history-16" / "step-2-discovery"
SYSTEMS = ["kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8"]

PATTERNS = [
    ("book_title", re.compile(r"《([^》]{2,80})》")),
    ("cn_en_name", re.compile(r"([\u4e00-\u9fff]{2,6})\s*[（(]([A-Z][A-Za-z0-9 .’'\-]{1,60})[）)]")),
    ("quoted_phrase", re.compile(r"[“「『]([^”」』]{2,50})[”」』]|[‘’]([^’‘]{2,50})[‘’]")),
    ("italic_phrase", re.compile(r"(?<!\*)\*([^*\n]{2,60})\*(?!\*)")),
    ("english_name_or_title", re.compile(r"\b[A-Z][A-Za-z0-9’'&.-]*(?:[ -][A-Z][A-Za-z0-9’'&.-]*){1,4}\b")),
    ("acronym", re.compile(r"\b[A-Z][A-Z0-9]{1,7}\b")),
]
STOP_PHRASES = {
    "The", "A", "An", "And", "Or", "But", "If", "When", "What", "Who", "How",
    "Where", "This", "That", "These", "Those", "Some", "Other", "As", "In",
    "On", "At", "By", "For", "From", "With", "To", "Of", "It", "They", "We",
    "Their", "His", "Her", "See", "Thus", "However", "Although", "Because",
    "Since", "While", "Yet", "Not", "No", "All", "Most", "Many", "One",
    "Although", "Despite", "During", "But", "Because", "Although", "After",
    "Before", "Under", "Between", "Through", "Without", "Within", "Around",
    "Another", "Every", "Each", "Both", "Such", "Rather", "According",
    "Follows", "Obviously", "Indeed", "Thus", "There", "Here", "We",
}
STOP_ACRONYMS = {"DOI", "ISSN", "ISBN", "PDF", "HTML", "URL", "HTTP", "ORCID"}
STOP_CN_PREFIXES = {"认为", "文章中", "定位为", "作风", "图案", "等美术", "法国布扎", "法国布杂", "及民族志"}
RELATION_CUES = [
    "设计", "制作", "制造", "创作", "建立", "创建", "创立", "提出", "影响",
    "继承", "改造", "转化", "发展为", "源于", "导致", "促进", "采用", "引入",
    "使用", "用于", "包括", "组成", "反映", "代表", "象征", "出版", "创办",
    "创刊", "担任", "任职", "参与", "组织", "委托", "收藏", "展出", "调查",
    "发明", "形成", "传播", "借鉴", "批评", "回应", "影响了", "受…影响",
    "influenced", "influence", "designed by", "designed for", "created by",
    "created", "founded", "established", "published", "commissioned by",
    "built by", "produced by", "adopted", "developed", "transformed",
    "led to", "resulted in", "based on", "inspired by", "participated in",
    "worked with", "collaborated with", "rejected", "responded to",
]
CAPTION_RE = re.compile(r"^\s*(?:图\s*[\d一二三四五六七八九十]+|(?:Figure|Fig\.?)\s*[\dIVX]+)\s*[.．:：、]?", re.I)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(value, ensure_ascii=False) + "\n" for value in values), encoding="utf-8")


def source_ref(source_path, digest, lines, line_no, quote=None):
    text = lines[line_no - 1]
    return {
        "path": source_path,
        "sha256": digest,
        "line": line_no,
        "quote": quote if quote is not None else text.strip()[:220],
    }


def excerpt(line, start, end, limit=220):
    midpoint = (start + end) // 2
    left = max(0, midpoint - limit // 2)
    right = min(len(line), left + limit)
    left = max(0, right - limit)
    return line[left:right].strip()


def section_map(lines):
    active = []
    sections = []
    first_body_heading = None
    for line_no, line in enumerate(lines, 1):
        match = HEADING_RE.match(line.strip())
        if match and len(match.group(1)) >= 2:
            first_body_heading = line_no
            break
    if first_body_heading is None:
        return [{
            "section_id": "P000",
            "unit_kind": "unheaded_document",
            "heading_path": ["全文（无识别到的二级标题）"],
            "heading_line": None,
            "line_start": 1,
            "line_end": len(lines),
        }]
    if first_body_heading > 1:
        sections.append({
            "section_id": "P000",
            "unit_kind": "document_preamble",
            "heading_path": ["文档前置段"],
            "heading_line": None,
            "line_start": 1,
            "line_end": first_body_heading - 1,
        })
    for line_no, line in enumerate(lines, 1):
        match = HEADING_RE.match(line.strip())
        if not match or len(match.group(1)) < 2:
            continue
        level = len(match.group(1))
        while active and active[-1][0] >= level:
            active.pop()
        active.append((level, match.group(2).strip()))
        sections.append({
            "section_id": None,
            "unit_kind": "heading_segment",
            "heading_path": [item[1] for item in active],
            "heading_line": line_no,
            "line_start": line_no,
            "line_end": len(lines),
        })
    heading_index = 0
    for index, section in enumerate(sections):
        if section["unit_kind"] != "heading_segment":
            continue
        heading_index += 1
        section["section_id"] = f"S{heading_index:03d}"
        next_section = next(
            (item for item in sections[index + 1:] if item["unit_kind"] == "heading_segment"),
            None,
        )
        section["line_end"] = next_section["line_start"] - 1 if next_section else len(lines)
    return sections


def active_section(sections, line_no):
    found = None
    for section in sections:
        if section["line_start"] <= line_no <= section["line_end"]:
            found = section
        if section["line_start"] > line_no:
            break
    return found


def is_reference_section(section):
    if not section:
        return False
    text = " ".join(section["heading_path"]).casefold()
    return any(word in text for word in ("references", "bibliography", "参考文献", "注释", "endnotes"))


def candidate_spans(line):
    values = []
    for kind, pattern in PATTERNS:
        for match in pattern.finditer(line):
            groups = [group for group in match.groups() if group]
            if kind == "cn_en_name":
                literal = f"{groups[0]} ({groups[1]})"
            else:
                literal = (groups[0] if groups else match.group(0)).strip()
            if not literal or len(literal) < 2:
                continue
            if kind == "cn_en_name" and any(literal.startswith(prefix) for prefix in STOP_CN_PREFIXES):
                continue
            if kind == "quoted_phrase":
                if len(literal) > 24 or any(mark in literal for mark in (".", ";", ":", "!", "?", "<", ">")):
                    continue
                if len(literal.strip()) < 3:
                    continue
            if kind == "english_name_or_title":
                words = literal.split()
                first = words[0].rstrip(".,:;!?")
                if first in STOP_PHRASES and not (first == "The" and len(words) >= 3):
                    continue
                if any(word.rstrip(".,:;!?") in STOP_PHRASES for word in words[1:]):
                    if not (first == "The" and len(words) >= 3):
                        continue
            if kind == "acronym" and (
                literal in STOP_ACRONYMS or len(literal) < 3 or not literal.isalpha()
            ):
                continue
            values.append((kind, literal, match.start(), match.end()))
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, default=Path.home() / "Desktop")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    objects = {}
    relations = []
    figures = []
    coverage = []
    per_source = {}
    pattern_counts = Counter()
    candidate_counts_by_section = Counter()
    for source in manifest["sources"]:
        path = args.source_root / source["source_path"]
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != source["sha256"]:
            raise ValueError(f"Source changed since registration: {source['source_path']}")
        lines = raw.decode("utf-8-sig").splitlines()
        sections = section_map(lines)
        source_id = source["source_id"]
        image_count = 0
        for line_no, line in enumerate(lines, 1):
            section = active_section(sections, line_no)
            if is_reference_section(section):
                continue
            stripped = line.strip()
            if not stripped:
                continue
            for kind, literal, match_start, match_end in candidate_spans(stripped):
                if stripped.startswith("#"):
                    continue
                key = (source_id, kind, literal)
                item = objects.setdefault(key, {
                    "candidate_id": "CAND-" + hashlib.sha256("|".join(key).encode("utf-8")).hexdigest()[:12].upper(),
                    "source_id": source_id,
                    "literal": literal,
                    "anchor_kind": kind,
                    "status": "unreviewed_surface_mention",
                    "type_decision": "not_assessed",
                    "type_matches": {system: "not_assessed" for system in SYSTEMS},
                    "occurrence_count": 0,
                    "evidence_refs": [],
                })
                item["occurrence_count"] += 1
                pattern_counts[kind] += 1
                section_key = (source_id, section["section_id"] if section else None)
                candidate_counts_by_section[section_key] += 1
                if len(item["evidence_refs"]) < 1:
                    item["evidence_refs"].append({
                        "section_path": section["heading_path"] if section else [],
                        "source_ref": source_ref(
                            source["source_path"], digest, lines, line_no,
                            quote=excerpt(stripped, match_start, match_end, limit=140),
                        ),
                    })

            cues = [cue for cue in RELATION_CUES if cue.casefold() in stripped.casefold()]
            if cues and len(stripped) >= 12:
                cue_start = stripped.casefold().find(cues[0].casefold())
                relations.append({
                    "candidate_id": f"REL-{source_id}-{line_no:05d}",
                    "source_id": source_id,
                    "section_path": section["heading_path"] if section else [],
                    "cue_literals": cues,
                    "subject": None,
                    "predicate": None,
                    "object": None,
                    "direction": None,
                    "status": "relation_text_candidate_only",
                    "semantic_review": "pending_agent_review",
                    "source_ref": source_ref(
                        source["source_path"], digest, lines, line_no,
                        quote=excerpt(stripped, cue_start, cue_start + len(cues[0]), limit=180),
                    ),
                })

            match = IMAGE_RE.search(stripped)
            if match:
                image_count += 1
                image_literal = match.group(1)
                image_path = (path.parent / image_literal).resolve()
                following = []
                for next_no in range(line_no + 1, min(line_no + 4, len(lines) + 1)):
                    if lines[next_no - 1].strip():
                        following.append((next_no, lines[next_no - 1].strip()))
                    if len(following) == 1 and CAPTION_RE.match(following[0][1]):
                        break
                caption = next(((no, text) for no, text in following if CAPTION_RE.match(text)), None)
                figures.append({
                    "candidate_id": f"FIG-{source_id}-{line_no:05d}",
                    "source_id": source_id,
                    "section_path": section["heading_path"] if section else [],
                    "image_reference_literal": image_literal,
                    "image_file_exists": image_path.is_file(),
                    "caption_literal": caption[1] if caption else None,
                    "caption_source_ref": source_ref(
                        source["source_path"], digest, lines, caption[0],
                        quote=excerpt(caption[1], 0, len(caption[1])),
                    ) if caption else None,
                    "image_source_ref": source_ref(
                        source["source_path"], digest, lines, line_no,
                        quote=excerpt(stripped, match.start(), match.end()),
                    ),
                    "status": "figure_asset_observation_only",
                })

        for section in sections:
            relation_count = sum(1 for record in relations
                                 if record["source_id"] == source_id
                                 and section["line_start"] <= record["source_ref"]["line"] <= section["line_end"])
            figure_count = sum(1 for record in figures
                               if record["source_id"] == source_id
                               and section["line_start"] <= record["image_source_ref"]["line"] <= section["line_end"])
            coverage.append({
                "source_id": source_id,
                "section_id": section["section_id"],
                "unit_kind": section["unit_kind"],
                "heading_path": section["heading_path"],
                "line_start": section["line_start"],
                "line_end": section["line_end"],
                "start_source_ref": source_ref(
                    source["source_path"], digest, lines, section["line_start"],
                ),
                "end_source_ref": source_ref(
                    source["source_path"], digest, lines, section["line_end"],
                ),
                "surface_mention_hits": candidate_counts_by_section[(source_id, section["section_id"])],
                "relation_line_candidates": relation_count,
                "figure_observations": figure_count,
                "status": "candidate_scan_complete_semantics_pending",
            })
        per_source[source_id] = {
            "lines": len(lines),
            "sections": len(sections),
            "surface_mentions": sum(1 for value in objects.values() if value["source_id"] == source_id),
            "relation_lines": sum(1 for value in relations if value["source_id"] == source_id),
            "figure_observations": image_count,
        }

    write_jsonl(OUT / "surface-mentions.jsonl", objects.values())
    write_jsonl(OUT / "relation-candidates.jsonl", relations)
    write_jsonl(OUT / "figure-observations.jsonl", figures)
    write_jsonl(OUT / "coverage.jsonl", coverage)
    stats = {
        "status": "DISCOVERY_ONLY_NO_CARDS",
        "source_count": len(manifest["sources"]),
        "section_count": len(coverage),
        "heading_section_count": sum(row["unit_kind"] == "heading_segment" for row in coverage),
        "preamble_count": sum(row["unit_kind"] == "document_preamble" for row in coverage),
        "preamble_line_count": sum(
            row["line_end"] - row["line_start"] + 1
            for row in coverage if row["unit_kind"] == "document_preamble"
        ),
        "distinct_surface_mentions": len(objects),
        "relation_line_candidates": len(relations),
        "figure_observations": len(figures),
        "figures_with_caption": sum(bool(row["caption_literal"]) for row in figures),
        "images_missing_locally": sum(not row["image_file_exists"] for row in figures),
        "candidate_hits_by_anchor_kind": dict(pattern_counts),
        "active_system_id": None,
        "formal_cards_written": 0,
        "semantic_type_decisions": 0,
        "per_source": per_source,
    }
    write_json(OUT / "stats.json", stats)
    REPORT.mkdir(parents=True, exist_ok=True)
    rows = [
        f"| {source_id} | {row['lines']} | {row['sections']} | {row['surface_mentions']} | "
        f"{row['relation_lines']} | {row['figure_observations']} |"
        for source_id, row in per_source.items()
    ]
    report = "\n".join([
        "# 第二步候选发现",
        "",
        "> 状态：DISCOVERY_ONLY_NO_CARDS。此批次只登记原文锚点候选，不生成正式知识卡。",
        "",
        f"- 来源：{len(manifest['sources'])} 份 MinerU Markdown。",
        f"- 正文标题段：{stats['heading_section_count']}；文档前置段：{stats['preamble_count']}（{stats['preamble_line_count']} 行）。",
        f"- 去重的字面候选字符串：{len(objects)}。",
        f"- 关系线索行：{len(relations)}。",
        f"- 图像引用观测：{len(figures)}，其中本地图片缺失 {stats['images_missing_locally']}。",
        f"- 邻近行可识别图注：{stats['figures_with_caption']}。",
        f"- 逐字引用复核：由 validate_design_history_candidates.py 完成。",
        "",
        "| 来源 | 行数 | 阅读单元 | 字面候选 | 关系线索行 | 图片观测 |",
        "|---|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "surface-mentions.jsonl 是高召回字面池，包含书名号、引号、斜体、中文名加外文括注、英文首字母大写词组和缩写命中；其中会有普通短语、标题碎片和 OCR 噪声，不能把数量当作知识元数量。探测不证明对象资格，也不赋类型。关系记录只保留包含线索词的原文行，端点、谓词和方向均为空。图像记录只观测转写中的图片引用与邻近图注。",
        "",
        "跨体系类型比较与边界案例见 03-knowledge/candidates/design-history-16/boundary-review.md。分类账、字段值和正式卡均未生成。",
        "",
    ])
    (REPORT / "README.md").write_text(report, encoding="utf-8")
    print(json.dumps({
        "status": stats["status"],
        "sources": stats["source_count"],
        "sections": stats["section_count"],
        "heading_sections": stats["heading_section_count"],
        "preambles": stats["preamble_count"],
        "preamble_lines": stats["preamble_line_count"],
        "distinct_surface_mentions": stats["distinct_surface_mentions"],
        "relation_lines": stats["relation_line_candidates"],
        "figures": stats["figure_observations"],
        "missing_images": stats["images_missing_locally"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()

