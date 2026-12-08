#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只登记真实存在的章节切分文件名（stat，不打开文件、不读取内容、不提取文字）。

用途：为第三步「用户提供设计史章节后」准备可对照的文件清单。
本脚本不把任何 PDF 视为已摄入来源，也不解析章节编号或内容。

用法：python -X utf8 sources/scan_chapter_sources.py
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]          # my-agent/
ROOT = (BASE / "..").resolve()                     # 知识库根目录
BOOK_ROOT = (ROOT / ".." / "世界设计史").resolve()  # 用户实际交付的书：Desktop/世界设计史
TARGETS = [
    "../世界设计史/世界设计史I_章节切分",
    "../世界设计史/世界设计史II_章节切分",
]


def main() -> int:
    files = []
    dirs = []
    for rel in TARGETS:
        d = (ROOT / rel).resolve()
        dirs.append({"path": rel, "exists": d.is_dir()})
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.pdf")):
            st = p.stat()
            files.append({
                "path": f"{rel}/{p.name}",
                "name": p.name,
                "bytes": st.st_size,
                "modified": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })
    out = {
        "status": "NOT_INGESTED",
        "read_content": False,
        "note": "仅用 stat 登记文件名、字节数与修改时间；未打开、未读取、未提取任何 PDF 内容。目录不存在就如实记 0，不沿用任何历史观测、不猜测文件名。第三步以用户实际交付的章节为准。",
        "observation": "此前版本只扫知识库根目录内的『世界设计史/...』，而用户实际把书交付在 Desktop/世界设计史，因此误记 exists=false / 0 个 PDF。本版已改为扫真实交付路径，并以 stat 登记真实文件名。",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "directories": dirs,
        "missing_directories": [d["path"] for d in dirs if not d["exists"]],
        "file_count": len(files),
        "files": files,
    }
    dest = BASE / "sources" / "chapter-inventory.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已登记 {len(files)} 个真实文件名 -> {dest}")
    print("状态：NOT_INGESTED（未读取内容，不视为已摄入来源）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
