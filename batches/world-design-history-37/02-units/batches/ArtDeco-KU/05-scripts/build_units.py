"""Build or verify a batch from editorial decisions, the registered source texts and the type registry."""
import argparse
import hashlib
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + '\n'

def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def display(text):
    return html.escape(text, quote=False).replace('|', '&#124;')

def link(text, path):
    return f'[{text}]({path})'

def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] +
                     ['| ' + ' | '.join(map(str, row)) + ' |' for row in rows]) + '\n'

def jsonl(rows):
    return ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows)

def build():
    sources = load('02-sources/registry.yml')['sources']
    decisions = load('04-processing/decisions.json')
    types = {t['label_zh']: t for t in load('01-rules/kds-15.json')['types']}
    profiles = load('01-rules/batch.json')
    if decisions['baseline'] != profiles['system_id']:
        raise ValueError('Type baseline mismatch')
    date = decisions['date']
    units = decisions['units']
    ids = {}
    texts, pages = {}, {}
    for doc, source in sources.items():
        path = ROOT / source['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(f'Source changed: {path}')
        texts[doc] = path.read_text('utf-8-sig').splitlines()
        page = None
        pages[doc] = {}
        for n, line in enumerate(texts[doc], 1):
            m = re.fullmatch(r'=== \[PDF p\.(\d+)\] ===', line.strip())
            if m:
                page = int(m[1])
            pages[doc][n] = page
    def check(ref):
        d, i, q = ref['doc_id'], ref['line'], ref['quote']
        if d not in texts or not (1 <= i <= len(texts[d])) or not q.strip() or q not in texts[d][i-1]:
            raise ValueError(f'Unmatched source quote: {ref}')
        if texts[d][i-1].startswith('[FIGURE DESC]'):
            raise ValueError('Model-generated image description used as source')
        p = pages[d][i]
        return (f'PDF p.{p} · ' if p else '') + f'L{i}'
    for u in units:
        slug, typ = u['slug'], u['type_label']
        if not re.fullmatch(r'[a-z0-9-]+', slug) or slug in ids or typ not in types:
            raise ValueError(f'Invalid unit: {slug} / {typ}')
        ids[slug] = 'units/' + profiles['directories'][typ] + '/' + slug
    out = {}
    from_source = defaultdict(list)
    evidence_ids = set()
    catalog, unit_index, claim_reviews, relation_rows = [], [], [], []
    decisions_by_ev = {}
    def add(path, data):
        if path in out:
            raise ValueError(f'Duplicate output: {path}')
        out[path] = data.rstrip('\n')+'\n'
    for u in units:
        slug, typ = u['slug'], u['type_label']
        ku, claims = ids[slug], u['claims']
        if not claims or not claims[0]['en']:
            raise ValueError('Missing bilingual description: '+ku)
        evfile = ku.replace('units/', 'evidence/', 1)+'.md'
        evrows, body, cited = [], [], defaultdict(list)
        for c in claims:
            ref = c['ref']
            loc = check(ref)
            d = ref['doc_id']
            cited[d].append(loc)
            ev = c['evidence_id']
            if not re.fullmatch(r'evd-'+re.escape(slug)+r'-\d{3,}', ev):
                raise ValueError('Invalid evidence ID: '+ev)
            if ev in evidence_ids:
                raise ValueError('Duplicate evidence ID')
            evidence_ids.add(ev)
            cid = 'claim-'+hashlib.sha256((ku+'|'+c['field']+'|'+c['zh']+'|'+c['en']).encode()).hexdigest()[:16]
            if c['scope'] not in {'basic_fact','source_claim','interpretive_claim','bibliographic_fact','entity_identity_only'}:
                raise ValueError('Invalid claim scope')
            evrows.append([ev, ku, c['field'], d, loc, display(ref['quote']), c['scope'], sources[d]['independence_group'], '—'])
            body.append(f"**{c['field']}**　{c['zh']} [{d}，{loc}]")
            claim_reviews.append(dict(claim_id=cid,ku_id=ku,field=c['field'],claim=c['zh'],english_gloss=c['en'],outcome='supported',source_reviews=[dict(source_id=d,evidence_id=ev,verdict='supported',reason=c['review_note'])]))
            decisions_by_ev[ev] = dict(claim_ids=[cid],stance='supports',support_review='confirmed',reviewed=True,review_method='LLM_semantic_reading',note=c['review_note'])
        def quoted(value):
            return json.dumps(value,ensure_ascii=False)
        title = u['title']+'（'+u['name']+'）'
        head = ['---','title: '+quoted(title),'name_en: '+quoted(u['name']),'type: '+quoted(types[typ]['id'] or typ),'sources:']
        context = []
        for d, locs in cited.items():
            src = sources[d]
            locations = '、'.join(dict.fromkeys(locs))
            head += ['  - doc_id: '+d,'    citation: '+quoted(src['citation']),'    location: '+quoted(locations)]
            context.append(f"- {d}　{profiles['source_context'][d]}　{link('原文', '../../../'+src['path'])}（{locations}）")
            from_source[d].append((u['title'],ku,len(locs)))
        head += ['created: '+date,'updated:', '  - date: '+date,'    note: 依据本批文本建立知识元并附逐条引文。','---']
        first=claims[0]; firstloc=check(first['ref']); tag=f"[{first['ref']['doc_id']}，{firstloc}]"
        relation_count=sum(slug in (r['subject'],r['object']) for r in decisions['relation_candidates'])
        reltext = (f'相关的 {relation_count} 条原文断言已登记在[候选关系表](../../../04-processing/relations.md)。'
                   if relation_count else '本批未登记此对象的正式关系。')
        open_items = [row for row in decisions['other'] if row.get('about') == slug]
        note = ('\n\n## 评价与争议\n\n'+'\n\n'.join(
            row['reason']+' ['+row['ref']['doc_id']+'，'+check(row['ref'])+']'
            for row in open_items) if open_items else '')
        card = ('\n'.join(head)+'\n\n## 描述\n\n'+first['zh']+' '+tag+'\n\n'+first['en']+' '+tag+
                '\n\n## 知识主体\n\n'+'\n\n'.join(body)+'\n\n## 来源语境\n\n'+'\n'.join(context)+note+
                '\n\n## 关系\n\n'+reltext+'\n\n'+link('查看逐条证据','../../'+evfile))
        add('03-knowledge/'+ku+'.md',card)
        add('03-knowledge/'+evfile,'# '+u['title']+' · 证据\n\n'+table('evidence_id ku_id field source_id source_span original_quote claim_scope independence_group accessed_date'.split(),evrows))
        role = profiles['roles'].get(slug, 'subject')
        catalog.append(dict(name=u['title'],type=typ,role=role,decision='admit',ku_id=ku,sources=list(cited),basis=claims[0]['zh'],ref=first['ref'],source_match='同一卡归集该对象在列明来源中的陈述' if len(cited)>1 else '批内区分',type_test=types[typ]['admission_test']))
        unit_index.append(dict(ku_id=ku,title=u['title'],type=typ,sources=list(cited),claim_count=len(claims)))
    for r in decisions['relation_candidates']:
        loc=check(r['ref'])
        if r['subject'] not in ids or r['object'] not in ids:
            raise ValueError('Unresolved relation endpoint')
        relation_rows.append(dict(subject=ids[r['subject']],object=ids[r['object']],source_reading=r['reading'],verdict='pending',source_id=r['ref']['doc_id'],location=loc,original_quote=r['ref']['quote'],reason='原文可定位，本批未取得 KDS 完整谓词、方向与端点类型约束。'))
    for obj in decisions['other']:
        check(obj['ref']);catalog.append(obj)
    if len(set(r['claim_id'] for r in claim_reviews))!=len(claim_reviews):
        raise ValueError('Duplicate claim IDs')
    add('03-knowledge/units/_index.json',dump(unit_index))
    add('03-knowledge/evidence/_claim_reviews.jsonl',jsonl(claim_reviews))
    add('03-knowledge/evidence/_review.yml',dump(decisions_by_ev))
    add('04-processing/catalog.jsonl',jsonl(catalog))
    add('04-processing/relation-candidates.jsonl',jsonl(relation_rows))
    add('04-processing/relations.md','# 关系候选\n\n每行保存一条原文断言，两端链接到批内卡。待按 KDS 谓词表复核后再导出正式关系。\n\n'+table(['主语','原文所述联系','宾语','出处','逐字摘句'],[[link(r['subject'].split('/')[-1],'../03-knowledge/'+r['subject']+'.md'), r['source_reading'],link(r['object'].split('/')[-1],'../03-knowledge/'+r['object']+'.md'),r['source_id']+' '+r['location'],display(r['original_quote'])] for r in relation_rows]))
    dec_rows=[[o['name'],o['decision'],o['reason'],o['ref']['doc_id']+' '+check(o['ref']),display(o['ref']['quote'])] for o in decisions['other']]
    add('04-processing/gaps.md','# 待核与仅提及的对象\n\n'+table(['对象或断言','决定','理由','出处','逐字摘句'],dec_rows)+'\n候选关系及谓词缺口见[关系表](relations.md)。')
    coverage=[]
    for d, src in sources.items():
        items=from_source[d]
        coverage.append([d,link(display(src['citation']),'../'+src['path']),sum(x[2] for x in items),'、'.join(link(x[0],'../03-knowledge/'+x[1]+'.md') for x in items) or '本批无入选陈述'])
    add('04-processing/by-source.md','# 按文献查看\n\n编号沿用20篇精读报告。每一行列出该文献贡献过陈述的卡，同一张卡可以出现在多行。\n\n'+table(['编号','论文及本地文本','陈述数','知识元'],coverage))
    types_count=Counter(u['type_label'] for u in units)
    groups='\n\n'.join('### '+t+f'（{types_count[t]}）\n\n'+'　·　'.join(link(u['title'],'03-knowledge/'+ids[u['slug']]+'.md') for u in units if u['type_label']==t) for t in types if types_count[t])
    intro=profiles['introduction']
    add('README.md',f'# 装饰艺术文献知识元\n\n{len(from_source)} 篇文献 · {len(units)} 张卡 · {len(evidence_ids)} 条有原文支撑的陈述 · {len(types_count)} 种类型\n\n'+
        '[按论文查卡](04-processing/by-source.md)　·　[待核与仅提及](04-processing/gaps.md)　·　[关系候选](04-processing/relations.md)\n\n'+intro+'\n\n## 按类型浏览\n\n'+groups+
        '\n\n## 重建与复核\n\n[来源登记](02-sources/registry.yml) 保存原文件位置和文本指纹。[判读输入](04-processing/decisions.json) 保存每条陈述、逐字摘句和具体行号。在本目录运行 `python 05-scripts/build_units.py --check` 可复验来源、引文和生成文件的一致性。增补文献时先登记文本，并在判读输入中增加经过阅读的对象、陈述、判断依据与引文，再运行 `python 05-scripts/build_units.py` 更新本批派生文件。')
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    files=build()
    for section in ('03-knowledge/units', '03-knowledge/evidence'):
        unlisted=[str(p.relative_to(ROOT)) for p in (ROOT/section).rglob('*.md')
                  if p.relative_to(ROOT).as_posix() not in files]
        if unlisted:
            raise SystemExit('Additional cards or evidence sheets require reconciliation: '+', '.join(unlisted))
    if args.check:
        changed=[k for k,v in files.items() if not (ROOT/k).is_file() or (ROOT/k).read_text('utf8')!=v]
        if changed:
            raise SystemExit('Mismatch: '+', '.join(changed))
        print(f'OK: {len(files)} generated files, exact source quotes and source fingerprints checked.')
        return
    for path,value in files.items():
        dst=ROOT/path;dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.is_file() and dst.read_text('utf8')==value:
            continue
        tmp=dst.with_suffix(dst.suffix+'.tmp');tmp.write_text(value,encoding='utf8');tmp.replace(dst)
    print(f'Built {len(files)} files.')
if __name__=='__main__':
    main()

