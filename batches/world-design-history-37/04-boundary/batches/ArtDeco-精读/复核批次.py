"""复核带来源的逐节判读，更新边界索引和关系读法。仅需 Python 3.10+ 标准库。"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import os
import tempfile

def read_jsonl(path):
    return [json.loads(s) for s in path.read_text('utf-8-sig').splitlines() if s.strip()]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def table(head, data):
    return '\n'.join(['| '+' | '.join(head)+' |','|'+'---|'*len(head)] + ['| '+' | '.join(str(x).replace('|','&#124;').replace('\n',' ') for x in row)+' |' for row in data])+'\n'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--check',action='store_true',help='重算后仅核对现有索引')
    opts=parser.parse_args()
    root=opts.batch.resolve(); data=root/'数据'
    reg={r['doc']:r for r in json.loads((data/'来源.json').read_text('utf8'))}
    sections=read_jsonl(data/'逐节.jsonl')
    records=read_jsonl(data/'对象陈述.jsonl')
    edges=read_jsonl(data/'关系读法.jsonl')
    old=read_jsonl(data/'第二步关系候选.jsonl')
    figures=read_jsonl(data/'图注.jsonl')
    decisions=read_jsonl(data/'边界判读.jsonl')
    texts={}
    for doc,source in reg.items():
        txt,pdf=Path(source['text']),Path(source['pdf'])
        if sha(txt)!=source['text_sha256'] or sha(pdf)!=source['pdf_sha256']:raise ValueError('来源版本已变，更换或重读后再建索引：'+doc)
        texts[doc]=txt.read_text('utf-8-sig').splitlines()
        group=[s for s in sections if s['doc']==doc]
        ends=[s['end'] for s in group]
        if not group or group[0]['start']!=1 or ends[-1]!=len(texts[doc]) or any(a+1!=b['start'] for a,b in zip(ends,group[1:])): raise ValueError('阅读区段不连续 '+doc)
    parents={r['id']:r for r in records}
    if len(parents)!=len(records):raise ValueError('重复的阅读记录编号')
    for r in records:
        lines=texts[r['doc']]
        if not 1<=r['start']<=r['end']<=len(lines) or '\n'.join(lines[r['start']-1:r['end']])!=r['quote']:raise ValueError('引文失配 '+r['id'])
    for r in edges:
        parent=parents[r['from_reading']]
        if r['quote']!=parent['quote'] or r['doc']!=parent['doc'] or [r['subject'],r['predicate'],r['object']]!=parent['edge']:raise ValueError('关系端点或引文失配 '+r['id'])
    for r in old:
        if r['quote'] not in texts[r['doc']][r['line']-1]:raise ValueError('第二步关系引文失配')
    for r in decisions:
        if [texts[r['doc']][i-1] for i in r['lines']]!=r['quotes']:raise ValueError('边界证据失配 '+r['doc'])
    for r in figures:
        if r['status'].startswith('从原 PDF'):
            if not r.get('pdf_page'):raise ValueError('原图恢复缺少物理页')
        elif r['caption']!=texts[r['doc']][r['line']-1].strip():raise ValueError('图注失配 '+r['id'])
        if r.get('image') and not (root/r['image']).is_file():raise ValueError('缺少原图 '+r['id'])
    figures_by_id={r['id']:r for r in figures}
    if len(figures_by_id)!=len(figures):
        raise ValueError('重复的图示编号')
    indexed_readings=[]
    indexed_figures=[]
    for section in sections:
        for key,items,location in [('readings',parents,'start'),('figures',figures_by_id,'line')]:
            for record_id in section[key]:
                record=items[record_id]
                if record['doc']!=section['doc'] or not section['start']<=record[location]<=section['end']:
                    raise ValueError('逐节索引位置失配 '+record_id)
        indexed_readings.extend(section['readings'])
        indexed_figures.extend(section['figures'])
    if Counter(indexed_readings)!=Counter(parents.keys()) or Counter(indexed_figures)!=Counter(figures_by_id.keys()):
        raise ValueError('逐节索引有漏登或重复')
    def loc(d,l):
        section=next(s for s in sections if s['doc']==d and s['start']<=l<=s['end'])
        return f"[{d} L{l}](逐篇/{d}.md#sec-{section['start']})"
    fam=defaultdict(list)
    for r in decisions:fam[r['family']].append(r)
    br=['# 类型边界与发现','','本批以手册第4.1、4.2节的判定问题为依据，第8.5节用于发现字段或谓词缺口。稿件把“是什么”“谁做了什么”“从哪里看见”分别落到对象、关系与证据。每一篇的实际处置如下。','']
    for family,rows in fam.items():
        br+=['## '+family,'']
        for r in rows:
            br.append('- **'+r['types']+'**　'+r['question']+' '+r['decision']+' '+'、'.join(loc(r['doc'],n) for n in r['lines']))
        br.append('')
    br+=['## 是否需要新增类型或字段','','本批多次出现建筑局部、封面、方案图和借用的古物碎片。当前可分别用建筑属性、具体作品、带依据的设计状态、带来源的部件描述承载。作为建设方案提出的功能分区不单独算作已建成建筑。现有实例支持细化判定问题，尚不足以设立独立的“示例图”类型。字段晋升须先证明现有字段装不下，并按不同对象计数，重复陈述和同一件作品的不同图注合并计数。','','## 从知识元出发的三个研究问题','','以下是待研究的 Topic 候选。每项列出支撑它的对象，以及会限制结论的证据。','','1. **万隆建筑中的装饰构件如何同时调节气候？** 迈杰斯蒂克电影院的窗与檐篷涉及防雨和减热，Savoy Homann 的外挑阳台也兼有遮阳功能。比较单位是构件及使用场景。AD10 的酒店大厅借用了历史建筑的装饰形式，功能是否一并移植仍需证据。 '+loc('AD05',70)+'、'+loc('AD05',170)+'、'+loc('AD10',195),'2. **期刊封面的哪些形式能归给特定作者和期次？** 可从《新家》1934年女性封面与1929年鸟形封面出发，以《Taie》1928年封面作另一来源组的比较。分析者叠加的格网、同一期的内页、刊物名称各自单列。 '+loc('AD11',91)+'、'+loc('AD16',59)+'、'+loc('AD13',169),'3. **埃及元素以何种方式进入现代珠宝？** 1924年圣甲虫胸针可讨论古物碎片再用，《塔门》胸针可讨论建筑形式转化，金字塔纹领饰针可讨论平面母题。三者的证据分别是部件著录、作者解读和图注，不能统称为考古原物。 '+loc('AD20',47)+'、'+loc('AD20',50)+'、'+loc('AD19',45),'']
    # These research questions belong specifically to this reviewed batch.
    if not all(k in reg for k in ('AD05','AD10','AD11','AD13','AD16','AD19','AD20')):
        br=br[:br.index('## 从知识元出发的三个研究问题')]
    rr=['# 关系复核','','逐条读法保留原文角色。“图注署名”“受影响”“设计”“共同创办”具有不同含义。第二步已有候选在篇末另列，重合记录在汇总门槛时只取一次。','','## 已知“设计”候选的逐条处置','']
    # Data-backed editorial reviews from this batch are optional for other batches.
    reviewed=read_jsonl(data/'设计关系复核.jsonl') if (data/'设计关系复核.jsonl').exists() else []
    for x in reviewed:
        found=next((r for r in old if r['doc']==x['doc'] and r['line']==x['line'] and r['predicate']=='设计'),None)
        if not found: raise ValueError('未匹配到待审关系')
        rr.append('- **'+found['subject']+' → 设计 → '+found['object']+'**　'+x['review']+'　'+loc(x['doc'],x['line']))
    independent={reg[x['doc']]['independence_group'] for x in reviewed}
    if reviewed:rr+=['',f'共 {len(reviewed)} 条，来自 {len(independent)} 个独立来源组。三条文字均支持限定到具体项目的设计归属。它们保留为经原文复读的关系读法，正式谓词标识、允许的端点及方向仍待统一对齐。','']
    edge_groups=defaultdict(list)
    fingerprints=set()
    for item in edges:
        key=(item['doc'],item['start'],item['subject'],item['predicate'],item['object'])
        if key not in fingerprints:
            fingerprints.add(key)
            edge_groups[item['predicate']].append(item)
    thresholds=[]
    for predicate,items in sorted(edge_groups.items()):
        groups={reg[r['doc']]['independence_group'] for r in items}
        if len(items)>=5 or len(groups)>=3:
            thresholds.append((predicate,len(items),len(groups),'、'.join(loc(r['doc'],r['start']) for r in items)))
    reviewed_old=read_jsonl(data/'既有关系复核.jsonl') if (data/'既有关系复核.jsonl').exists() else []
    if reviewed_old:
        key_fields=('doc','line','subject','predicate','object')
        keys=lambda rows:Counter(tuple(r[k] for k in key_fields) for r in rows)
        if keys(reviewed_old)!=keys(old):
            raise ValueError('既有关系复核与输入不一致')
        rr+=['## 既有候选逐条复核','',table(['位置','主语','第二步表述','宾语','复读判断'],
             ([loc(r['doc'],r['line']),r['subject'],r['predicate'],r['object'],r['review']] for r in reviewed_old))]
    rr+=['## 重复出现的关系表述','','按本轮关系读法的中文表述统计，同一表述有 5 条或跨 3 个独立来源组时列入。相同表述可能覆盖不同端点类型，进入下一轮语义复核。',
         '',table(['表述','条数','独立来源组','逐条位置'],thresholds),
         '## 本轮逐篇关系','',table(['位置','主语','原文关系读法','宾语','证据编号'],([loc(x['doc'],x['start']),x['subject'],x['predicate'],x['object'],x['from_reading']] for x in edges)),'## 第二步候选','',table(['位置','主语','关系表述','宾语'],([loc(x['doc'],x['line']),x['subject'],x['predicate'],x['object']] for x in old))]
    index=['# 按类型检索对象陈述','','同一对象可在多个小节中出现。每条陈述保留原文和拟归类型；“并入字段或来源语境”的条目附着于所属对象，“待核”保留争议。','']
    groups=defaultdict(list)
    for x in records:groups[x['type']].append(x)
    for typ,group in groups.items():
        index+=['## '+typ,'',table(['对象或线索','陈述','处置','出处'],([x['subject'],x['claim'],x['disposition'],loc(x['doc'],x['start'])] for x in group))]
    figs=['# 示例图索引','','点击示例图可看原页裁图，点击文献可读其余图注。页码是原 PDF 的物理页。','',table(['文献','已核示例','裁图','原页'],([loc(r['doc'],r['line']),r['subject'],'[图片]('+r['image']+')','[PDF p.'+str(r['pdf_page'])+']('+r['source_page']+')'] for r in figures if r.get('image'))),'','AD20 的三页均为文字。作品的材质、年代与藏品号来自[正文及脚注](逐篇/AD20.md)。','' ] if 'AD20' in reg else []
    counts=dict(sources=len(reg),sections=len(sections),reading_statements=len(records),relation_readings=len(edges),previous_relations=len(old),caption_records=len(figures),matched_pdf_pages=sum(bool(f.get('pdf_page')) for f in figures),visual_examples=sum(bool(f.get('image')) for f in figures),source_pdf_caption_recoveries=sum(f['status'].startswith('从原 PDF') for f in figures),boundary_reviews=len(decisions),distinct_subject_labels=len({r['subject'] for r in records}))
    files={'类型边界与发现.md':'\n'.join(br),'关系复核.md':'\n'.join(rr),'按类型检索.md':'\n'.join(index),'示例图索引.md':'\n'.join(figs),'数据/统计.json':json.dumps(counts,ensure_ascii=False,indent=2)+'\n'}
    for name,content in files.items():
        p=root/name
        if opts.check:
            if not p.exists() or p.read_text('utf8')!=content:raise ValueError('索引需要更新 '+name)
        else:
            with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=p.parent,delete=False) as temp:
                temp.write(content);tmp=temp.name
            os.replace(tmp,p)
    print(json.dumps(counts,ensure_ascii=False))
if __name__=='__main__':main()
