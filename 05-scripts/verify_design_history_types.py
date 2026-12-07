from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
KB = DESKTOP / "知识库"

def resolve(relative):
    for path in (DESKTOP / relative, KB / relative):
        if path.is_file():
            return path
    raise FileNotFoundError(relative)

def walk(value, where, errors, refs):
    if isinstance(value, dict):
        if all(key in value for key in ("path", "sha256", "line", "quote")):
            path = resolve(value["path"])
            raw = path.read_bytes()
            lines = raw.decode("utf-8-sig").splitlines()
            line = value["line"]
            refs.append((value["path"], line, value["quote"]))
            if hashlib.sha256(raw).hexdigest() != value["sha256"]:
                errors.append(f"SHA-256 不匹配: {where}")
            if not isinstance(line, int) or line < 1 or line > len(lines) or value["quote"] not in lines[line - 1]:
                errors.append(f"行号或引文不匹配: {where}")
        for key, child in value.items():
            walk(child, f"{where}.{key}", errors, refs)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            walk(child, f"{where}[{index}]", errors, refs)

def main():
    errors = []
    refs = []
    for name in ("kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8"):
        path = ROOT / "01-rules" / "design-history-16" / "registry" / f"{name}.json"
        walk(json.loads(path.read_text(encoding="utf-8-sig")), name, errors, refs)
    manifest = json.loads((ROOT / "02-sources" / "design-history-16" / "source-manifest.json").read_text(encoding="utf-8-sig"))
    for source in manifest["sources"]:
        path = DESKTOP / source["source_path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
            errors.append(f"输入文件已变化: {source['source_path']}")
    result = {"status": "PASS" if not errors else "FAIL", "source_refs": len(refs),
              "corpus_files": len(manifest["sources"]), "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
