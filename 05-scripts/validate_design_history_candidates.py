"""Verify the traceability and provisional state of the second-step artifacts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

BATCH = Path(__file__).resolve().parents[1]
OUT = BATCH / "03-knowledge/candidates/design-history-16"
REPORT = BATCH / "04-processing/reports/design-history-16/step-2-discovery"
SYSTEMS = ("kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8")


def resolve_source(source_root, relative):
    desktop = source_root
    knowledge_base = desktop / "知识库"
    for path in (desktop / relative, knowledge_base / relative):
        if path.is_file():
            return path
    raise FileNotFoundError(relative)


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, default=Path.home() / "Desktop")
    args = parser.parse_args()
    errors = []
    checked_refs = 0
    checked_sources = {}

    def walk(value, where):
        nonlocal checked_refs
        if isinstance(value, dict):
            if all(key in value for key in ("path", "sha256", "line", "quote")):
                checked_refs += 1
                try:
                    path = resolve_source(args.source_root, value["path"])
                    raw = path.read_bytes()
                    lines = raw.decode("utf-8-sig").splitlines()
                    line = value["line"]
                    digest = hashlib.sha256(raw).hexdigest()
                    checked_sources[value["path"]] = digest
                    if digest != value["sha256"]:
                        errors.append(f"SHA-256 不匹配: {where}")
                    if not isinstance(line, int) or line < 1 or line > len(lines):
                        errors.append(f"行号越界: {where}")
                    elif value["quote"] not in lines[line - 1]:
                        errors.append(f"引文不匹配: {where}")
                except (OSError, UnicodeError) as exc:
                    errors.append(f"无法读取来源: {where}: {exc}")
            for key, child in value.items():
                walk(child, f"{where}.{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{where}[{index}]")

    manifest = json.loads((BATCH / "02-sources/design-history-16/source-manifest.json").read_text(encoding="utf-8-sig"))
    for source in manifest["sources"]:
        path = args.source_root / source["source_path"]
        if not path.is_file():
            errors.append(f"来源不存在: {source['source_path']}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
            errors.append(f"来源指纹变化: {source['source_path']}")

    artifact_files = [
        OUT / "surface-mentions.jsonl",
        OUT / "reviewed-candidates.jsonl",
        OUT / "relation-candidates.jsonl",
        OUT / "figure-observations.jsonl",
    ]
    all_records = []
    for path in artifact_files:
        if not path.is_file():
            errors.append(f"缺少产物: {path.relative_to(BATCH)}")
        else:
            all_records.extend(read_jsonl(path))
    for name in ("kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8"):
        registry = json.loads((BATCH / f"01-rules/design-history-16/registry/{name}.json").read_text(encoding="utf-8-sig"))
        walk(registry, f"registry.{name}")
    walk(all_records, "candidate_outputs")
    walk(read_jsonl(OUT / "boundary-review.jsonl"), "boundary_review")

    surface = read_jsonl(OUT / "surface-mentions.jsonl")
    reviewed = read_jsonl(OUT / "reviewed-candidates.jsonl")
    relations = read_jsonl(OUT / "relation-candidates.jsonl")
    figures = read_jsonl(OUT / "figure-observations.jsonl")
    boundaries = read_jsonl(OUT / "boundary-review.jsonl")
    stats = json.loads((OUT / "stats.json").read_text(encoding="utf-8-sig"))
    if len(surface) != stats["distinct_surface_mentions"]:
        errors.append("字面候选池数量与统计不一致")
    if len(reviewed) != stats["curated_candidates"]:
        errors.append("跨体系候选数量与统计不一致")
    if len(relations) != stats["relation_line_candidates"]:
        errors.append("关系线索数量与统计不一致")
    if len(figures) != stats["figure_observations"]:
        errors.append("图片观测数量与统计不一致")
    if len(boundaries) != stats["boundary_cases"]:
        errors.append("边界案例数量与统计不一致")
    if stats["formal_cards_written"] != 0 or stats["active_system_id"] is not None:
        errors.append("候选批次状态不应写入正式卡或选择基线")
    if any(row["subject"] is not None or row["predicate"] is not None
           or row["object"] is not None or row["direction"] is not None for row in relations):
        errors.append("关系线索记录不应包含已判定端点或方向")
    if any(row["formal_card_built"] for row in reviewed):
        errors.append("跨体系候选中出现了正式卡")

    result = {
        "status": "PASS" if not errors else "FAIL",
        "source_files": len(manifest["sources"]),
        "rule_source_files": len(checked_sources),
        "verified_source_refs": checked_refs,
        "surface_mentions": len(surface),
        "reviewed_candidates": len(reviewed),
        "relation_lines": len(relations),
        "figure_observations": len(figures),
        "boundary_cases": len(boundaries),
        "formal_cards": stats["formal_cards_written"],
        "errors": errors,
    }
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

