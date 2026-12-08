#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""第四步·候选知识图谱导出（按章）。

严格来说这不是手册意义的 graph.html：手册要求关系门禁通过才导出正式图谱。
本脚本产出的是**候选图**——节点与边全部逐条来自精读卡的 units / relations，
没有 Topic 归属、没有层级推断，缺层级的节点按副本规定标「待组织」。

用法：
  python -B -X utf8 04-boundary/scripts/build_graph_candidates.py
  python -B -X utf8 04-boundary/scripts/build_graph_candidates.py --chapter ch02
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
CR = REPO / "04-boundary" / "close-reading"
OUT = REPO / "04-boundary" / "graph"

TYPE_COLOR = {
    "人物": "#c2410c",
    "家族": "#a16207",
    "机构": "#0f766e",
    "政治主体": "#b91c1c",
    "文明": "#7c3aed",
    "文化": "#6d28d9",
    "地点": "#0369a1",
    "建筑": "#0e7490",
    "作品": "#15803d",
    "出版物": "#4d7c0f",
    "档案": "#78716c",
    "术语": "#1d4ed8",
    "观念": "#9333ea",
    "事件": "#be123c",
    "工序": "#a16207",
}

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>{title}</title>
<style>
 body{{margin:0;background:#f8f7f4;color:#1c1917;font-family:"Noto Sans SC","PingFang SC",system-ui,sans-serif}}
 header{{padding:18px 24px 10px;border-bottom:1px solid #e7e5e4}}
 h1{{margin:0 0 6px;font-size:18px;font-weight:650}}
 .sub{{font-size:12.5px;color:#57534e;line-height:1.7}}
 .wrap{{display:flex;gap:16px;padding:16px 24px 40px;align-items:flex-start}}
 #cv{{background:#fff;border:1px solid #e7e5e4;border-radius:10px;flex:1;min-height:620px}}
 aside{{width:300px;flex:none;background:#fff;border:1px solid #e7e5e4;border-radius:10px;padding:14px;font-size:12.5px;line-height:1.7}}
 .legend span{{display:inline-flex;align-items:center;gap:5px;margin:0 8px 6px 0}}
 .dot{{width:9px;height:9px;border-radius:50%;display:inline-block}}
 .hint{{color:#78716c}}
 code{{background:#f5f5f4;padding:1px 4px;border-radius:4px}}
 #tip{{position:fixed;pointer-events:none;background:#1c1917;color:#fafaf9;font-size:12px;
   padding:6px 9px;border-radius:6px;max-width:340px;line-height:1.6;opacity:0;transition:opacity .12s}}
</style></head>
<body>
<header>
 <h1>{title}</h1>
 <div class="sub">{sub}</div>
</header>
<div class="wrap">
 <svg id="cv" viewBox="0 0 1000 640"></svg>
 <aside>
  <div><b>节点 {nodes}</b>　<b>边 {edges}</b>　<b>待组织 {orphan}</b></div>
  <div class="hint">点节点高亮其边；悬停看原文证据。</div>
  <div class="legend" id="lg"></div>
  <div class="hint">本图是<b>候选图</b>：节点＝精读卡登记的知识元，边＝精读卡登记的带谓词关系。
  没有 Topic 归属与层级推断，按副本规定标「待组织」，不是手册意义的 graph.html。</div>
 </aside>
</div>
<div id="tip"></div>
<script>
const DATA = {data};
const svg=document.getElementById('cv'), tip=document.getElementById('tip');
const lg=document.getElementById('lg');
const types=[...new Set(DATA.nodes.map(n=>n.type))];
const color={{}};
DATA.colors && Object.entries(DATA.colors).forEach(([k,v])=>color[k]=v);
lg.innerHTML=types.map(t=>`<span><i class="dot" style="background:${{color[t]||'#78716c'}}"></i>${{t}} ${{DATA.nodes.filter(n=>n.type===t).length}}</span>`).join('');
const W=1000,H=640,cx=W/2,cy=H/2;
// 圆环布局：按类型分扇区，避免层级推断（不按语义聚类）
const byType={{}};
DATA.nodes.forEach(n=>(byType[n.type]=byType[n.type]||[]).push(n));
let ang=0, pos={{}};
const total=DATA.nodes.length||1;
types.forEach((t,i)=>{{
  const arr=byType[t];
  arr.forEach((n,j)=>{{
    const a=ang + (j+0.5)/arr.length*(2*Math.PI/types.length);
    const r=150+((i%3)*55)+ (j%4)*22;
    pos[n.id]={{x:cx+Math.cos(a)*r*1.45,y:cy+Math.sin(a)*r}};
  }});
  ang += 2*Math.PI/types.length;
}});
const gE=document.createElementNS('http://www.w3.org/2000/svg','g');
const gN=document.createElementNS('http://www.w3.org/2000/svg','g');
svg.appendChild(gE);svg.appendChild(gN);
DATA.edges.forEach(e=>{{
  const a=pos[e.s], b=pos[e.t]; if(!a||!b) return;
  const l=document.createElementNS('http://www.w3.org/2000/svg','line');
  l.setAttribute('x1',a.x);l.setAttribute('y1',a.y);l.setAttribute('x2',b.x);l.setAttribute('y2',b.y);
  l.setAttribute('stroke','#d6d3d1');l.setAttribute('stroke-width','1');
  l.dataset.s=e.s;l.dataset.t=e.t;
  l.addEventListener('mousemove',ev=>show(ev,e.tip));l.addEventListener('mouseleave',hide);
  gE.appendChild(l);
}});
DATA.nodes.forEach(n=>{{
  const p=pos[n.id]; if(!p) return;
  const c=document.createElementNS('http://www.w3.org/2000/svg','circle');
  c.setAttribute('cx',p.x);c.setAttribute('cy',p.y);c.setAttribute('r',7);
  c.setAttribute('fill',color[n.type]||'#78716c');c.setAttribute('stroke','#fff');c.setAttribute('stroke-width','1.6');
  c.style.cursor='pointer';
  c.addEventListener('mousemove',ev=>show(ev,`<b>${{n.name}}</b><br>${{n.type}}｜${{n.decision}}<br>${{n.quote||''}}`));
  c.addEventListener('mouseleave',hide);
  c.addEventListener('click',()=>{{
    [...gE.children].forEach(l=>{{
      const hit=l.dataset.s===n.id||l.dataset.t===n.id;
      l.setAttribute('stroke',hit?'#1c1917':'#e7e5e4');l.setAttribute('stroke-width',hit?'1.8':'1');
    }});
  }});
  gN.appendChild(c);
}});
function show(ev,html){{tip.innerHTML=html;tip.style.opacity=1;
  tip.style.left=Math.min(ev.clientX+12,innerWidth-360)+'px';tip.style.top=(ev.clientY+14)+'px';}}
function hide(){{tip.style.opacity=0;}}
</script></body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter")
    ap.add_argument("--all", action="store_true", help="连未通过校验的半成品也导出")
    args = ap.parse_args()
    files = sorted(CR.glob("extracts/ch*.json"))
    if args.chapter:
        files = [f for f in files if f.stem == args.chapter]
    if not files:
        print("[FAIL] 没有精读卡")
        return 2
    st = CR / "status.json"
    status = json.loads(st.read_text(encoding="utf-8")) if st.is_file() else {}
    if not args.all:
        skipped = [f.stem for f in files if status.get(f.stem, {}).get("status") != "PASS"]
        files = [f for f in files if status.get(f.stem, {}).get("status") == "PASS"]
        if skipped:
            print(f"  跳过未通过校验的章：{'、'.join(skipped)}")
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        nodes, edges = [], []
        for s in d["sections"]:
            for u in s.get("units") or []:
                ev = (u.get("evidence") or [{}])[0]
                nodes.append(
                    {
                        "id": u["uid"],
                        "name": u["name"],
                        "type": u["type"],
                        "decision": u["decision"],
                        "section": s["sid"],
                        "quote": f"L{ev.get('line')}「{html.escape(ev.get('quote','') or '')}」",
                    }
                )
            for r in s.get("relations") or []:
                ev = (r.get("evidence") or [{}])[0]
                edges.append(
                    {
                        "s": r["subject_uid"],
                        "t": r["object_uid"],
                        "p": r.get("predicate") or "（谓词缺口）",
                        "tip": f"{r.get('predicate') or '谓词缺口'}<br>L{ev.get('line')}「{html.escape(ev.get('quote','') or '')}」",
                    }
                )
        ids = {x["id"] for x in nodes}
        edges = [e for e in edges if e["s"] in ids and e["t"] in ids]
        linked = {e["s"] for e in edges} | {e["t"] for e in edges}
        orphan = len(ids - linked)
        data = {"nodes": nodes, "edges": edges, "colors": TYPE_COLOR}
        title = f"{d['chapter']} {d.get('label','')} · 候选知识图谱"
        sub = (
            f"节点 {len(nodes)}（15 类）｜带谓词边 {len(edges)}｜待组织 {orphan}｜"
            f"来源：{d.get('source_path','')}（sha256 {str(d.get('source_sha256',''))[:12]}…）"
        )
        out = OUT / f"{d['chapter']}-graph-candidate.html"
        out.write_text(
            TEMPLATE.format(
                title=html.escape(title),
                sub=html.escape(sub),
                nodes=len(nodes),
                edges=len(edges),
                orphan=orphan,
                data=json.dumps(data, ensure_ascii=False),
            ),
            encoding="utf-8",
        )
        n += 1
        print(f"  {out.name}  nodes={len(nodes)} edges={len(edges)} orphan={orphan}")
    print(f"[OK] 导出 {n} 张候选图 → 04-boundary/graph/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
