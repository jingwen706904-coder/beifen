# -*- coding: utf-8 -*-
"""Rebuild 03-knowledge/UNIT-INDEX.md by scanning every card on disk.

Works for cards from any step (first tranche + per-chapter reading), so the
index can never drift from the files.
"""
import os, re, json, collections

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNITS = os.path.join(BATCH, "03-knowledge", "units")
ORDER = ["人物", "机构", "地点", "建筑", "作品", "出版物", "事件", "术语", "观念", "工序", "文化"]

cards = []
for dirpath, _, files in os.walk(UNITS):
    for fn in files:
        if not fn.endswith(".md"):
            continue
        p = os.path.join(dirpath, fn)
        txt = open(p, encoding="utf-8").read()
        t = re.search(r'^title: "(.+)"$', txt, re.M)
        ty = re.search(r'^type: "(.+)"$', txt, re.M)
        if not t or not ty:
            continue
        cards.append({"title": t.group(1), "type": ty.group(1),
                      "dir": os.path.basename(dirpath), "slug": fn[:-3],
                      "rel": os.path.relpath(p, os.path.join(BATCH, "03-knowledge")).replace("\\", "/")})

by = collections.defaultdict(list)
for c in cards:
    by[c["type"]].append(c)

L = ["# ADBook-KU 知识元索引", "",
     f"共 {len(cards)} 张卡，覆盖 {len(by)} 类。索引由 `05-scripts/rebuild_index.py` 扫描磁盘生成，不手写。", ""]
for t in ORDER:
    if t not in by:
        continue
    L.append(f"## {t}（{len(by[t])}）")
    L.append("")
    L.append("　·　".join(f"[{c['title']}]({c['rel']})" for c in sorted(by[t], key=lambda x: x["slug"])))
    L.append("")
open(os.path.join(BATCH, "03-knowledge", "UNIT-INDEX.md"), "w", encoding="utf-8").write("\n".join(L))
json.dump({"total": len(cards), "by_type": {k: len(v) for k, v in by.items()}},
          open(os.path.join(BATCH, "03-knowledge", "index-stats.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps({"total": len(cards), "by_type": {k: len(v) for k, v in by.items()}}, ensure_ascii=False))
