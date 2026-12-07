"""Check the tracked delimiters, data, evidence and links of the Art Deco batch."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "04-processing/reports/art-deco"
POOL = ROOT / "04-processing/pools"
KNOWLEDGE = ROOT / "03-knowledge"
FIGURES = KNOWLEDGE / "evidence/figures"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def records(path):
    return [json.loads(row) for row in path.read_text(encoding="utf-8-sig").splitlines() if row.strip()]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def slug(title):
    return "".join(c for c in title.rstrip("#").strip().lower().replace(" ", "-")
                   if c in "-_" or unicodedata.category(c)[0] in "LN")

def check_links():
    count = 0
    links = re.compile(r'\[[^\]\n]*\]\((?:<([^>\n]+)>|([^()\n]+))\)')
    for page in ROOT.rglob("*.md"):
        if ".git" in page.parts:
            continue
        for match in links.finditer(page.read_text(encoding="utf-8-sig")):
            target = urlsplit(match[1] or match[2])
            if target.scheme in ("https", "http"):
                require(bool(target.netloc), f"Invalid URL in {page.relative_to(ROOT)}")
                continue
            require(not target.scheme, f"Non-portable link in {page.relative_to(ROOT)}")
            local = ((page.parent / unquote(target.path)) if target.path else page).resolve()
            require(local.is_relative_to(ROOT) and local.exists(), f"Broken link in {page.relative_to(ROOT)}: {target.path}")
            if target.fragment and local.suffix == ".md":
                body = local.read_text(encoding="utf-8-sig")
                anchor = unquote(target.fragment)
                headings = [slug(line.lstrip("#").strip()) for line in body.splitlines() if line.startswith("#")]
                require(f'id="{anchor}"' in body or anchor in headings, f"Unknown anchor in {local.relative_to(ROOT)}: {anchor}")
            count += 1
    return count

def main():
    sources = load(ROOT / "02-sources/registry.yml")["sources"]
    index = load(KNOWLEDGE / "units/_index.json")
    expected = load(PAPERS / "data/inventory.json")
    decisions = load(ROOT / "04-processing/catalog/decisions.json")
    paragraphs = records(PAPERS / "data/sections.jsonl")
    readings = records(PAPERS / "data/readings.jsonl")
    relationships = records(POOL / "relation-readings.jsonl")
    candidates = records(POOL / "stage2-relation-candidates.jsonl")
    boundaries = records(POOL / "type-boundary.jsonl")
    figures = records(FIGURES / "index.jsonl")
    checks = records(KNOWLEDGE / "evidence/_claim_reviews.jsonl")
    review = load(KNOWLEDGE / "evidence/_review.yml")
    figures_by_id = {r["id"]: r for r in figures}
    readings_by_id = {x["id"]: x for x in readings}
    require(len(figures_by_id) == len(figures) and len(readings_by_id) == len(readings), "Duplicate record IDs")
    for doc, source in sources.items():
        require((ROOT / source["path"]).is_file() and (PAPERS / "papers" / f"{doc}.md").is_file(), f"Missing paper record {doc}")
        parts = [r for r in paragraphs if r["doc"] == doc]
        require(parts and parts[0]["start"] == 1 and parts[-1]["end"] == source["transcript_lines"]
                and all(left["end"] + 1 == right["start"] for left, right in zip(parts, parts[1:])), f"Invalid ranges {doc}")
        for key in ["transcript_sha256", "pdf_sha256"]:
            require(re.fullmatch(r"[a-f0-9]{64}", source[key]), f"Invalid source fingerprint {doc}")
    require(Counter(k for s in paragraphs for k in s["readings"]) == Counter(readings_by_id.keys()), "Readings omitted or duplicated in sections")
    require(Counter(k for s in paragraphs for k in s["figures"]) == Counter(figures_by_id.keys()), "Figures omitted or duplicated in sections")
    for relation in relationships:
        parent = readings_by_id[relation["from_reading"]]
        triple = [relation[key] for key in ("subject", "predicate", "object")]
        require(parent["edge"] == triple and parent["quote_sha256"] == relation["quote_sha256"], f"Invalid relation {relation['id']}")
    for figure in figures:
        require(figure["doc"] in sources and figure["pdf_page"] >= 1, f"Invalid figure {figure['id']}")
        if "image" in figure:
            image = ROOT / figure["image"]
            require(hashlib.sha256(image.read_bytes()).hexdigest() == figure["image_sha256"], f"Invalid example image {figure['id']}")
    unit_paths = {i["ku_id"] for i in index}
    claim_counts = Counter(c["ku_id"] for c in checks)
    require(set(claim_counts) == unit_paths, "Unit index differs from claim reviews")
    for i in index:
        ku = i["ku_id"]
        card = KNOWLEDGE / (ku + ".md")
        sheet = KNOWLEDGE / (ku.replace("units/", "evidence/", 1) + ".md")
        require(card.is_file() and sheet.is_file(), f"Missing unit or evidence {ku}")
        require(claim_counts[ku] == i["claim_count"], f"Incorrect claim count {ku}")
    keys = [c["evidence_id"] for u in decisions["units"] for c in u["claims"]]
    require(len(keys) == len(set(keys)) and set(keys) == review.keys(), "Evidence IDs differ from recorded decisions")
    for c in checks:
        require(all(r["evidence_id"] in review and r["source_id"] in sources for r in c["source_reviews"]), f"Invalid evidence review {c['claim_id']}")
    require(all(r["subject"] in unit_paths and r["object"] in unit_paths and r["source_id"] in sources for r in candidates), "Invalid older relation endpoints")
    counts = dict(
        papers=len(sources), units=len(list((KNOWLEDGE / "units").glob("*/*.md"))),
        evidence_sheets=sum(p.parent != FIGURES for p in (KNOWLEDGE / "evidence").glob("*/*.md")),
        existing_claims=len(checks), sections=len(paragraphs), reading_statements=len(readings),
        relation_readings=len(relationships), previous_relation_candidates=len(candidates),
        figures=len(figures), visual_examples=len(list(FIGURES.glob("*.jpg"))),
        boundary_reviews=len(boundaries),
        topic_candidates=len(re.findall(r"^\d+\. \*\*", (KNOWLEDGE / "structure/topics/README.md").read_text(encoding="utf8"), re.M)),
    )
    require(counts == expected, f"Count mismatch: {counts}")
    counts["internal_links"] = check_links()
    print(json.dumps(counts, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
