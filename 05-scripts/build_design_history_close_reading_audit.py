from __future__ import annotations

import hashlib
import json
import re
from html import unescape
from pathlib import Path


ROOT = Path.cwd()
if (ROOT / "outputs" / "设计史文献-KU" / "02-sources" / "source-manifest.json").is_file():
    BATCH = ROOT / "outputs" / "设计史文献-KU"
    MANIFEST_PATH = BATCH / "02-sources" / "source-manifest.json"
else:
    BATCH = ROOT
    MANIFEST_PATH = BATCH / "02-sources" / "design-history-16" / "source-manifest.json"
    if not MANIFEST_PATH.is_file():
        MANIFEST_PATH = BATCH / "02-sources" / "source-manifest.json"
LEDGER_PATH = BATCH / "04-processing" / "workflow" / "design-history-16" / "chapters" / "article-section-ledger.jsonl"
QUEUE_PATH = BATCH / "04-processing" / "workflow" / "design-history-16" / "chapters" / "READING-QUEUE.md"
CLOSE = BATCH / "04-processing" / "close-reading" / "design-history-16"
SOURCE_ROOT = Path.home() / "Desktop" / "设计史论文献"


def resolve_source(item: dict) -> Path:
    repository_path = item.get("repository_transcript_path")
    if repository_path:
        candidate = BATCH / repository_path
        if candidate.is_file():
            return candidate
    return SOURCE_ROOT / Path(item["source_path"]).name

MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_SRC = re.compile(r"\bsrc=[\"']([^\"']+)[\"']", re.IGNORECASE)
HTML_ALT = re.compile(r"\balt=[\"']([^\"']*)[\"']", re.IGNORECASE)
CAPTION = re.compile(r"^\s*(?:图\s*\d+(?:[.．-]\d+)*|(?:Figure|Fig\.?|FIGURE)\s*\d+(?:[.．:-]\d+)*)(?:\s|[.、:：])", re.IGNORECASE)
BODY_FIGURE_REFERENCE = re.compile(r"^\s*(?:Figure|Fig\.?)\s*\d+\s+(?:shows?|illustrates?|depicts?|presents?|provides?|compares?|displays?|demonstrates?)\b", re.IGNORECASE)
FIG_MENTION = re.compile(r"(?<![A-Za-z])(?:Figure|Figures|Fig\.?|图)\s*\d+(?:\s*(?:[-–~—至、,]\s*\d+))*", re.IGNORECASE)
LINE_REF = re.compile(r"L(\d+)(?:\s*[–—-]\s*(\d+))?")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def source_ref(source_id: str, item: dict, lines: list[str], line_no: int) -> dict:
    return {
        "source_id": source_id,
        "path": item["source_path"],
        "sha256": item["sha256"],
        "line": line_no,
        "quote": lines[line_no - 1],
    }


def split_ref_ranges(text: str) -> list[tuple[int, int]]:
    result = []
    groups = re.findall(r"L\d+(?:\s*[–—-]\s*\d+)?(?:[、,，]\s*(?:L)?\d+(?:\s*[–—-]\s*\d+)?)*", text)
    for group in groups:
        for segment in re.split(r"[、,，]", group):
            match = re.search(r"(?:L)?(\d+)(?:\s*[–—-]\s*(\d+))?", segment.strip())
            if match:
                a = int(match.group(1))
                b = int(match.group(2) or a)
                result.append((a, b))
    return result


def parse_markdown_table(lines: list[str], section_start: str, section_end: str) -> list[list[str]]:
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == section_start)
    except StopIteration:
        return []
    end_candidates = [i for i in range(start + 1, len(lines)) if lines[i].strip() == section_end]
    next_heading = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    end_candidates.append(next_heading)
    end = min(end_candidates) if end_candidates else len(lines)
    rows = []
    for line in lines[start + 1:end]:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells or all(re.fullmatch(r"[-: ]+", cell or " ") for cell in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def extract_claim_catalog(manifest: dict, source_lines: dict[str, list[str]]) -> tuple[list[dict], list[dict], list[dict]]:
    units: list[dict] = []
    relations: list[dict] = []
    claims: list[dict] = []
    for item in manifest["sources"]:
        sid = item["source_id"]
        report = CLOSE / "articles" / f"{sid}.md"
        report_lines = report.read_text(encoding="utf-8").splitlines()
        original_lines = source_lines[sid]
        unit_heading = next((line.strip() for line in report_lines if line.startswith("## 知识元候选")), None)
        unit_rows = parse_markdown_table(report_lines, unit_heading, "## 关系主张") if unit_heading else []
        for cells in unit_rows:
            if len(cells) < 3:
                continue
            name = cells[0]
            type_hypothesis = cells[1]
            if len(cells) == 3:
                boundary = type_hypothesis
                ref_text = cells[2]
                type_hypothesis = re.split(r"[；;]", type_hypothesis, maxsplit=1)[0]
            else:
                boundary = cells[2]
                ref_text = cells[3]
            refs = []
            for start, end in split_ref_ranges(ref_text):
                if 1 <= start <= len(original_lines):
                    refs.append({"line_span": [start, end], "start_ref": source_ref(sid, item, original_lines, start), "end_ref": source_ref(sid, item, original_lines, end) if end != start and end <= len(original_lines) else None})
            units.append({
                "candidate_id": f"CR-KU-{sid}-{len([x for x in units if x['source_id'] == sid]) + 1:03d}",
                "source_id": sid,
                "candidate_name": name,
                "candidate_type_range": type_hypothesis,
                "boundary_note": boundary,
                "source_refs": refs,
                "status": "cross_system_candidate_unselected",
                "formal_card_created": False,
                "global_type_baseline_selected": False,
            })
        claim_heading = next((line.strip() for line in report_lines if line.startswith("## 知识主张候选")), None)
        claim_rows = parse_markdown_table(report_lines, claim_heading, "## 关系主张") if claim_heading else []
        for cells in claim_rows:
            if len(cells) < 3:
                continue
            claim_text, claim_kind, ref_text = cells[:3]
            refs = []
            for start, end in split_ref_ranges(ref_text):
                if 1 <= start <= len(original_lines):
                    refs.append({"line_span": [start, end], "start_ref": source_ref(sid, item, original_lines, start), "end_ref": source_ref(sid, item, original_lines, end) if end != start and end <= len(original_lines) else None})
            claims.append({
                "candidate_id": f"CR-CLM-{sid}-{len([x for x in claims if x['source_id'] == sid]) + 1:03d}",
                "source_id": sid,
                "claim_text": claim_text,
                "claim_kind": claim_kind,
                "source_refs": refs,
                "status": "provisional_claim_pending_editorial_and_type_review",
                "formal_card_created": False,
                "global_type_baseline_selected": False,
            })
        relation_heading = next((line.strip() for line in report_lines if line.startswith("## 关系主张")), None)
        relation_rows = parse_markdown_table(report_lines, relation_heading, "## 图示与证据状况") if relation_heading else []
        for cells in relation_rows:
            if len(cells) < 4:
                continue
            subject, predicate, obj, ref_text = cells[:4]
            refs = []
            for start, end in split_ref_ranges(ref_text):
                if 1 <= start <= len(original_lines):
                    refs.append({"line_span": [start, end], "start_ref": source_ref(sid, item, original_lines, start), "end_ref": source_ref(sid, item, original_lines, end) if end != start and end <= len(original_lines) else None})
            relations.append({
                "candidate_id": f"CR-REL-{sid}-{len([x for x in relations if x['source_id'] == sid]) + 1:03d}",
                "source_id": sid,
                "subject_literal": subject,
                "predicate_literal": predicate,
                "object_literal": obj,
                "source_refs": refs,
                "review_status": "candidate_claim_pending_type_and_endpoint_review",
                "formal_edge_created": False,
                "global_type_baseline_selected": False,
            })
    return units, relations, claims


def scan_figures(manifest: dict, source_lines: dict[str, list[str]]) -> tuple[list[dict], list[dict], list[dict]]:
    evidence: list[dict] = []
    mentions: list[dict] = []
    article_stats = []
    for item in manifest["sources"]:
        sid = item["source_id"]
        lines = source_lines[sid]
        image_rows = []
        caption_rows = []
        callouts = []
        for line_no, line in enumerate(lines, 1):
            if CAPTION.match(line) and not BODY_FIGURE_REFERENCE.match(line) and not line.lstrip().startswith("#"):
                caption_rows.append((line_no, line))
            for match in MD_IMAGE.finditer(line):
                image_rows.append((line_no, match.group(2), match.group(1), "markdown_image"))
            for tag in HTML_IMG.findall(line):
                src = HTML_SRC.search(tag)
                if src:
                    alt = HTML_ALT.search(tag)
                    image_rows.append((line_no, src.group(1), alt.group(1) if alt else "", "html_image"))
            matched = [m.group(0) for m in FIG_MENTION.finditer(line)]
            if matched:
                callouts.append({"source_ref": source_ref(sid, item, lines, line_no), "mentions": matched})
        for number, (line_no, path, alt, syntax) in enumerate(image_rows, 1):
            candidates = sorted((row for row in caption_rows if abs(row[0] - line_no) <= 8), key=lambda row: abs(row[0] - line_no))
            resolved = (SOURCE_ROOT / path).exists() or resolve_source(item).parent.joinpath(path).exists()
            evidence.append({
                "evidence_id": f"CR-FIG-{sid}-{number:03d}",
                "source_id": sid,
                "evidence_kind": "image_asset_reference",
                "syntax": syntax,
                "image_path_literal": unescape(path),
                "alt_text_literal": unescape(alt),
                "asset_exists_in_input": resolved,
                "asset_status": "present_unopened" if resolved else "referenced_asset_missing_from_input",
                "image_source_ref": source_ref(sid, item, lines, line_no),
                "caption_candidates_by_proximity": [{"line": cap_line, "quote": cap_quote, "source_ref": source_ref(sid, item, lines, cap_line), "association_status": "candidate_by_proximity_only"} for cap_line, cap_quote in candidates],
            })
        for no, (line_no, quote) in enumerate(caption_rows, 1):
            nearby_images = sorted((row for row in image_rows if abs(row[0] - line_no) <= 8), key=lambda row: abs(row[0] - line_no))
            evidence.append({
                "evidence_id": f"CR-CAP-{sid}-{no:03d}",
                "source_id": sid,
                "evidence_kind": "caption_text",
                "caption_literal": quote,
                "caption_source_ref": source_ref(sid, item, lines, line_no),
                "image_reference_candidates_by_proximity": [{"line": image_line, "path": path, "association_status": "candidate_by_proximity_only"} for image_line, path, _alt, _syntax in nearby_images],
                "visual_content_verified": False,
            })
        for row in callouts:
            mentions.append({"source_id": sid, **row})
        article_stats.append({
            "source_id": sid,
            "markdown_image_references": sum(1 for row in image_rows if row[3] == "markdown_image"),
            "html_image_references": sum(1 for row in image_rows if row[3] == "html_image"),
            "caption_lines": len(caption_rows),
            "figure_callout_lines": len(callouts),
            "image_assets_found_in_input": sum(1 for row in evidence if row["source_id"] == sid and row["evidence_kind"] == "image_asset_reference" and row["asset_exists_in_input"]),
        })
    return evidence, mentions, article_stats


def refresh_queue(manifest: dict, source_lines: dict[str, list[str]], units: list[dict], relations: list[dict], figure_evidence: list[dict], figure_mentions: list[dict]) -> tuple[list[dict], str]:
    rows = read_jsonl(LEDGER_PATH)
    new_rows = []
    queue_lines = [
        "# 逐篇逐段精读与边界审查队列",
        "",
        "共16篇来源、205个连续阅读单元，覆盖4,971行。正文按逐节记录；参考文献只识别为书目，不蒸馏为正文主张。图片状态以单独的figure-evidence.jsonl为准。",
        "",
        "| 任务 | 阅读单元 | 原文行段 | 阅读状态 | 知识元 | 关系 | 图示 | 逐篇记录 |",
        "|---|---|---:|---|---|---|---|---|",
    ]
    for row in rows:
        sid = row["source_id"]
        heading = " / ".join(row.get("heading_path", []))
        start, end = row["line_start"], row["line_end"]
        if row.get("unit_kind") == "document_preamble" and sid == "DH-MD-08":
            reading_status = "已核对仓储元数据"
            knowledge_status = "非正文元数据"
            relation_status = "非正文元数据"
            figure_status = "核阅"
        elif any(token in heading.lower() for token in ("参考文献", "references", "bibliography")):
            reading_status = "已识别为书目区"
            knowledge_status = "不作正文知识元"
            relation_status = "不作正文关系"
            figure_status = "不适用"
        elif start == end and source_lines[sid][start - 1].lstrip().startswith("## "):
            reading_status = "结构标题已核"
            knowledge_status = "无独立内容主张"
            relation_status = "无独立关系主张"
            figure_status = "不适用"
        else:
            reading_status = "已逐节精读"
            knowledge_status = "候选见逐篇报告；未建正式卡"
            relation_status = "候选见逐篇报告；未建正式边"
            has_figure = any(e["source_id"] == sid and start <= e.get("image_source_ref", e.get("caption_source_ref", {})).get("line", -1) <= end for e in figure_evidence)
            has_callout = any(row["source_id"] == sid and start <= row["source_ref"]["line"] <= end for row in figure_mentions)
            figure_status = "图像/图注证据已登记" if has_figure else ("仅有文内图号指引；资产/独立图注缺失" if has_callout else "已核阅；本段无图示证据")
        report_link = f"../../../close-reading/design-history-16/articles/{sid}.md"
        enriched = {
            **row,
            "reading_status": reading_status,
            "knowledge_unit_status": knowledge_status,
            "relation_status": relation_status,
            "figure_status": figure_status,
            "close_reading_report": report_link,
        }
        new_rows.append(enriched)
        queue_lines.append(f"| {row['task_id']} | {heading.replace('|', '/')} | {start}–{end} | {reading_status} | {knowledge_status} | {relation_status} | {figure_status} | [{sid}]({report_link}) |")
    write_jsonl(LEDGER_PATH, new_rows)
    write_jsonl(CLOSE / "catalogs" / "section-review-ledger.jsonl", new_rows)
    return new_rows, "\n".join(queue_lines) + "\n"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    source_lines: dict[str, list[str]] = {}
    source_hash_valid = {}
    report_missing = []
    bad_citations = []
    for item in manifest["sources"]:
        source_path = resolve_source(item)
        content = source_path.read_bytes()
        lines = content.decode("utf-8").splitlines()
        source_lines[item["source_id"]] = lines
        source_hash_valid[item["source_id"]] = hashlib.sha256(content).hexdigest() == item["sha256"] and len(lines) == item["line_count"]
        if not (CLOSE / "articles" / f"{item['source_id']}.md").exists():
            report_missing.append(item["source_id"])
        else:
            report_text = (CLOSE / "articles" / f"{item['source_id']}.md").read_text(encoding="utf-8")
            for match in re.finditer(r"(?<![A-Za-z])L(\d+)(?:\s*[–—-]\s*(\d+))?", report_text):
                start = int(match.group(1))
                end = int(match.group(2) or match.group(1))
                if start < 1 or end < start or end > len(lines):
                    bad_citations.append({"source_id": item["source_id"], "citation": match.group(0), "source_line_count": len(lines)})
    units, relations, claims = extract_claim_catalog(manifest, source_lines)
    figure_evidence, figure_mentions, figure_stats = scan_figures(manifest, source_lines)
    ledger, queue_md = refresh_queue(manifest, source_lines, units, relations, figure_evidence, figure_mentions)

    write_jsonl(CLOSE / "catalogs" / "knowledge-unit-candidates.jsonl", units)
    write_jsonl(CLOSE / "catalogs" / "knowledge-claims.jsonl", claims)
    write_jsonl(CLOSE / "catalogs" / "relation-claims.jsonl", relations)
    write_jsonl(CLOSE / "catalogs" / "figure-evidence.jsonl", figure_evidence)
    write_jsonl(CLOSE / "catalogs" / "figure-callouts.jsonl", figure_mentions)
    QUEUE_PATH.write_text(queue_md, encoding="utf-8")

    total_md = sum(row["markdown_image_references"] for row in figure_stats)
    total_html = sum(row["html_image_references"] for row in figure_stats)
    total_caps = sum(row["caption_lines"] for row in figure_stats)
    total_present = sum(row["image_assets_found_in_input"] for row in figure_stats)
    stats = {
        "batch_id": manifest["batch_id"],
        "source_count": len(manifest["sources"]),
        "source_hash_and_line_counts_valid": all(source_hash_valid.values()),
        "source_hash_valid_by_id": source_hash_valid,
        "article_reports_missing": report_missing,
        "invalid_source_line_citations": bad_citations,
        "section_units": len(ledger),
        "source_lines_covered_by_original_ledger": sum(row["line_end"] - row["line_start"] + 1 for row in ledger),
        "knowledge_unit_candidates": len(units),
        "knowledge_claim_candidates": len(claims),
        "relation_claim_candidates": len(relations),
        "figure_image_references_markdown": total_md,
        "figure_image_references_html": total_html,
        "figure_caption_lines": total_caps,
        "input_image_assets_present": total_present,
        "figure_callout_lines": len(figure_mentions),
        "formal_cards_created": 0,
        "formal_edges_created": 0,
        "global_type_baseline_selected": False,
        "input_directory_pdf_count": manifest.get("pdf_count_in_input_directory"),
        "figure_stats_by_article": figure_stats,
        "candidate_counts_by_article": [
            {"source_id": item["source_id"],
             "knowledge_unit_candidates": sum(1 for row in units if row["source_id"] == item["source_id"]),
             "knowledge_claim_candidates": sum(1 for row in claims if row["source_id"] == item["source_id"]),
             "relation_claim_candidates": sum(1 for row in relations if row["source_id"] == item["source_id"])}
            for item in manifest["sources"]
        ],
        "validation": "passed" if all(source_hash_valid.values()) and len(ledger) == 205 and not report_missing and not bad_citations else "failed",
    }
    (CLOSE / "reports" / "validation.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
