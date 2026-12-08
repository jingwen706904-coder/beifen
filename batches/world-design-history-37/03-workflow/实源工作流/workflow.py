"""根据来源结构和第二步判读，建立可复验的逐段复核台账。仅使用 Python 标准库。"""
import argparse
import bisect
import hashlib
import json
import os
import re
import shutil
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = "1.0"
HEADING = re.compile(r'^\s{0,3}(#{1,6})\s+(\S.*)$')
PAGE = re.compile(r'^=== \[PDF p\.(\d+)\] ===$')
IMAGE = re.compile(r'!\[[^\]]*\]\(([^)]+)\)')
CAPTION = re.compile(r'^\s*(?:\[CAPTION\]\s*|(?:图\s*\d+[.．-]\d+|(?:Fig(?:ure)?\.?|Gambar|Şekil|Рис\.)\s*\d+)[\s:：.．)\-])', re.I)
CHAPTER = re.compile(r'第\s*(\d+)\s*章')
BIB = re.compile(r'^(?:参考文献|著作|论文|网络资料|references|bibliography|daftar pustaka|kaynakça)\s*[:：.]?$', re.I)
LABELS = dict(preamble='篇首材料', page_fallback='按物理页暂分', source_heading='原文标题',
              marked_section='中点标记的节', inferred_subsection='推定的小节', bibliography='书目',
              structure_to_check='标题性质待核')

def js(x):
    return json.dumps(x, ensure_ascii=False, indent=2) + '\n'

def rows(x):
    return ''.join(json.dumps(t, ensure_ascii=False) + '\n' for t in x)

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def norm(s):
    s = unicodedata.normalize('NFKD', re.sub('<[^>]+>', '', s).casefold())
    return ''.join(c for c in s if c.isalnum())

def cell(s):
    return str(s).replace('|', '&#124;').replace('\n', ' ')

def table(head, data):
    return '\n'.join(['| '+' | '.join(head)+' |','|'+'---|'*len(head)]+
                     ['| '+' | '.join(cell(x) for x in v)+' |' for v in data])+'\n'

def split(lines, title, mode):
    """Partition entire files, including titles, blank lines and preambles."""
    boundaries = {1: ([title, '卷首或篇首'], 'preamble')}
    stack = {}
    major = None
    pages = {}
    fence = None
    for pos, line in enumerate(lines, 1):
        value = line.strip()
        delim = re.match(r'^(`{3,}|~{3,})',value)
        if delim:
            run = delim[1]
            if not fence:
                fence = run
            elif run[0] == fence[0] and len(run)>=len(fence) and not value[len(run):].strip():
                fence = None
            continue
        if fence:
            continue
        page = PAGE.fullmatch(value)
        if page:
            pages[pos] = ([title, 'PDF 物理页 '+page[1]], 'page_fallback')
            continue
        m = HEADING.match(line)
        if not m:
            continue
        level, name = len(m[1]),m[2].strip().strip('#').strip()
        if not name or name.startswith(('DOC ', 'YEAR ')) or norm(name)==norm(title):
            continue
        if mode == 'book':
            if CHAPTER.match(name):
                continue
            main = re.match(r'^(?:\d{1,3}\s*)?[·•]\s*(.+)',name)
            if main:
                major = main[1].strip()
                path = [title, major]
                kind = 'marked_section'
            elif re.match(r'^(?:https?://|[\W_]+$)',name) or (level==1 and not BIB.match(name)):
                boundaries[pos] = ([title]+([major] if major else [])+[name], 'structure_to_check')
                continue
            else:
                path = [title]+([major] if major else [])+[name]
                kind = 'inferred_subsection'
            if BIB.match(path[-1]) or (major and BIB.match(major)):
                kind = 'bibliography'
        else:
            stack = {lv:text for lv,text in stack.items() if lv<level}
            stack[level] = name
            path = [title]+[stack[lv] for lv in sorted(stack)]
            kind = 'bibliography' if BIB.match(name) else 'source_heading'
        boundaries[pos] = (path,kind)
    if not any(kind!='preamble' for _,kind in boundaries.values()):
        boundaries.update(pages)
    starts = sorted(boundaries)
    return [(start,(starts[i+1]-1 if i+1<len(starts) else len(lines)),*boundaries[start])
            for i,start in enumerate(starts)]

def batch_refs(batch):
    decisions = read(batch/'04-processing/decisions.json')
    index = read(batch/'03-knowledge/units/_index.json')
    ku_by_slug = {r['ku_id'].rsplit('/',1)[-1]:r['ku_id'] for r in index}
    if len(ku_by_slug)!=len(index):
        raise ValueError('重复的卡标识')
    refs = defaultdict(list)
    def add(kind, ref, key, **extra):
        refs[ref['doc_id']].append(dict(kind=kind,key=key,line=ref['line'],quote=ref['quote'],**extra))
    for u in decisions['units']:
        ku = ku_by_slug[u['slug']]
        if not (batch/'03-knowledge'/(ku+'.md')).is_file():
            raise ValueError('缺少卡片 '+ku)
        for c in u['claims']:
            add('knowledge_unit',c['ref'],c['evidence_id'],ku=ku,statement=c['zh'],decision_sha256=sha(js(c).encode()))
    projections = {}
    for line in (batch/'04-processing/relation-candidates.jsonl').read_text('utf-8-sig').splitlines():
        if not line.strip():
            continue
        item=json.loads(line)
        key=(item['subject'],item['source_reading'],item['object'],item['source_id'],item['original_quote'])
        if key in projections: raise ValueError('关系候选有重复定位 '+str(key[:4]))
        projections[key]=item
    for r in decisions['relation_candidates']:
        a,b = ku_by_slug[r['subject']],ku_by_slug[r['object']]
        ref=r['ref']
        item=projections.pop((a,r['reading'],b,ref['doc_id'],ref['quote']))
        if not re.search(rf"\bL{ref['line']}$",item['location']): raise ValueError('关系出处不一致')
        add('relation',ref,a+' / '+r['reading']+' / '+b,status=item['verdict'],
            reading=r['reading'],reason=item['reason'],decision_sha256=sha(js(r).encode()))
    if projections: raise ValueError('关系候选表含有未对齐的记录')
    for obj in decisions['other']:
        add('disposition',obj['ref'],obj['name'],status=obj['decision'],reason=obj['reason'])
    return index,refs

def image_map(path):
    files = list(path.parent.glob('*_content_list.json'))
    if len(files)!=1:
        return {}
    meta = read(files[0])
    return {x['img_path']:x for x in meta if x.get('type')=='image' and x.get('img_path')}

def checked_reviews(items, docs, notes):
    by_key = {(x['doc'],x['start']):x for x in items}
    invalid=[]
    seen=set()
    for note in notes:
        key = (note['doc'],note['start'])
        if key in seen:
            raise ValueError('重复阅读记录 '+str(key))
        seen.add(key)
        item=by_key.get(key)
        if not item or note['end']!=item['end'] or note['text_sha256']!=item['text_sha256'] or note['input_sha256']!=item['input_sha256']:
            invalid.append([*key,'原文、范围或已有提取记录变化，重读'])
            continue
        for lane in ('knowledge_unit','relation','figure_evidence'):
            result=note['outcomes'][lane]
            if result['result'] not in ('observed','none_in_scope') or not result['reason'].strip():
                raise ValueError('审阅项缺少结论依据 '+str(key))
            if result['result']=='observed' and not result['witnesses']:
                raise ValueError('观察项需要带出处 '+str(key))
            for witness in result['witnesses']:
                i=witness['line'];q=witness['quote']
                if not item['start']<=i<=item['end'] or not q.strip() or q not in docs[key[0]][i-1]:
                    raise ValueError('复核摘句不匹配 '+str(key))
        item['review']='三项已复读'
        item['outcomes']=note['outcomes']
    return invalid

def generate(cfg, notes):
    batch=Path(cfg['paper_batch']).expanduser().resolve()
    book=Path(cfg['book_root']).expanduser().resolve() if cfg.get('book_root') else None
    sources=read(batch/'02-sources/registry.yml')['sources']
    unit_index, refs=batch_refs(batch)
    if set(refs)-set(sources):
        raise ValueError('判读引用未登记来源')
    specs=[(key, s['citation'], batch/s['path'], 'paper',s) for key,s in sources.items()]
    if book:
        if not book.is_dir():
            raise ValueError('未找到图书材料目录 '+str(book))
        chapters=[]
        for vol in sorted(book.glob('*_解析结果')):
            for path in vol.glob('*/full.md'):
                n=CHAPTER.search(path.parent.name)
                if n:
                    chapters.append((int(n[1]),vol.name,path,n))
        if not chapters:
            raise ValueError('未发现“解析结果/第N章/full.md”')
        for n,vol,path,m in sorted(chapters,key=lambda row:(row[0],row[1])):
            specs.append((f'WDH-{n:02}',path.parent.name[m.start():],path,'book',{}))
    if len({r[0] for r in specs})!=len(specs):
        raise ValueError('来源编号冲突，请区分书籍或版本')
    all_rows=[];media=[];issues=[];manifest=[];texts={}
    for key,title,path,kind,src in specs:
        raw=path.read_bytes()
        lines=raw.decode('utf-8-sig').splitlines()
        if not lines:
            raise ValueError('空文本 '+str(path))
        texts[key]=lines
        digest=sha(raw)
        segs=split(lines,title,kind)
        starts=[s[0] for s in segs]
        local=[]
        for start,end,heading,form in segs:
            local.append(dict(doc=key,start=start,end=end,heading=heading,kind=form,
                text_sha256=sha('\n'.join(lines[start-1:end]).encode()),
                refs=[],figures=[],review='待逐段复读'))
        if local[0]['start']!=1 or local[-1]['end']!=len(lines) or any(a['end']+1!=b['start'] for a,b in zip(local,local[1:])):
            raise ValueError('分段不连续 '+key)
        def section(i):
            return local[bisect.bisect_right(starts,i)-1]
        mismatch=bool(src and src['sha256']!=digest)
        if mismatch:
            issues.append([key,0,'来源版本变化','已暂停沿用第二步判读，请重新核对。'])
        for r in refs.get(key,[]):
            i=r['line']
            if mismatch or not 1<=i<=len(lines) or not r['quote'] or r['quote'] not in lines[i-1]:
                issues.append([key,i,'失效定位',r['key']])
                continue
            section(i)['refs'].append({k:v for k,v in r.items() if k!='quote'})
        layout=image_map(path) if kind=='book' else {}
        media_by_start=defaultdict(list)
        page=None;excluded=0
        for i,line in enumerate(lines,1):
            if m:=PAGE.fullmatch(line.strip()):
                page=int(m[1])
            if line.startswith('[FIGURE DESC]'):
                excluded+=1
                continue
            assets=IMAGE.findall(line)
            if CAPTION.match(line):
                row=dict(doc=key,line=i,kind='caption',text=line.strip(),pdf_page=page)
                media.append(row);section(i)['figures'].append(i);media_by_start[section(i)['start']].append(row)
            for rel in assets:
                candidate=(path.parent/rel).resolve()
                local_asset=not re.match(r'^[a-z]+:',rel,re.I) and candidate.is_relative_to(path.parent)
                exists=local_asset and candidate.is_file()
                meta=layout.get(rel,{})
                row=dict(doc=key,line=i,kind='image',reference=rel,asset_status='已定位' if exists else '待取得图像',
                         pdf_page=meta.get('page_idx')+1 if isinstance(meta.get('page_idx'),int) else page,
                         declared_caption=meta.get('image_caption',[]),declared_footnote=meta.get('image_footnote',[]))
                if exists:
                    row['asset_sha256']=sha(candidate.read_bytes())
                media.append(row);section(i)['figures'].append(i);media_by_start[section(i)['start']].append(row)
        for item in local:
            item['figures']=sorted(set(item['figures']))
            related_media=media_by_start[item['start']]
            item['input_sha256']=sha(js([item['heading'],item['refs'],related_media,mismatch]).encode())
        all_rows+=local
        pdf=Path(src['original_pdf']) if src.get('original_pdf') else None
        checked_pdf=str(pdf) if pdf and pdf.is_file() and sha(pdf.read_bytes())==src.get('pdf_sha256') else None
        manifest.append(dict(doc=key,title=title,source_kind=kind,path=str(path),original_pdf=checked_pdf,sha256=digest,lines=len(lines),
            work_id=src.get('work_id','world-design-history'),independence_group=src.get('independence_group','book_world-design-history'),
            page_fallback=sum(x['kind']=='page_fallback' for x in local),model_lines_excluded=excluded,
            rows=len(local),source_current=not mismatch))
    expired=checked_reviews(all_rows,texts,notes)
    return manifest,all_rows,media,issues,expired,len(unit_index)

def render(cfg,notes):
    manifest,items,media,issues,expired,nunits=generate(cfg,notes)
    sets=defaultdict(list)
    for item in items: sets[item['doc']].append(item)
    nbook=sum(r['source_kind']=='book' for r in manifest)
    npaper=len(manifest)-nbook
    count=Counter(r['kind'] for item in items for r in item['refs'])
    done=sum(item['review']=='三项已复读' for item in items)
    refs_at=sum(bool(item['refs']) for item in items)
    pending=sum(r.get('status')=='pending' and r['kind']=='disposition' for item in items for r in item['refs'])
    pics=Counter(r.get('asset_status') for r in media if r['kind']=='image')
    captions=sum(r['kind']=='caption' for r in media)
    fallback=sum(r['page_fallback'] for r in manifest)
    risky=sum(x['kind']=='structure_to_check' for x in items)
    model=sum(r['model_lines_excluded'] for r in manifest)
    files={'manifest.json':js(manifest),'sections.jsonl':rows(items),'figures.jsonl':rows(media),
           'exceptions.json':js(dict(invalid_references=issues,reopened_reviews=expired))}
    root=Path(cfg['workflow_root'])
    baseline=read(root/'config/workflow-baseline.json')
    rules=read(root/'config/rule-sources.json')
    anchors={}
    source_paths={s['source_id']:root.parents[1]/s['path'] for s in rules['sources']}
    for a in rules['anchors']:
        if a['anchor_id'] not in {'A05','A11','A14','A20','B03','B10'}:
            continue
        p=source_paths[a['source_id']]
        raw=p.read_bytes()
        matches=[(i,s) for i,s in enumerate(raw.decode('utf-8-sig').splitlines(),1) if a['needle'] in s]
        if not matches: raise ValueError('来源规则已变化：'+a['anchor_id'])
        i,s=matches[0]
        anchors[a['anchor_id']]=dict(path=str(p),line=i,quote=s,sha256=sha(raw))
    if len(anchors)!=6: raise ValueError('缺少流程规则锚点')
    gate=re.search(r'≥\s*(\d+)\s*条或跨\s*(\d+)\s*来源',anchors['A11']['quote'])
    if not gate: raise ValueError('原文的谓词复核门槛已变化，请核对')
    min_records,min_sources=map(int,gate.groups())
    source_groups={r['doc']:r['independence_group'] for r in manifest}
    groups=defaultdict(list)
    pending_items=[]
    for section in items:
        doc=section['doc']
        for ref in section['refs']:
            pos=f"[{doc} L{ref['line']}](逐篇/{doc}.md)"
            if ref['kind']=='relation' and ref['status']=='pending':
                groups[ref['reading']].append((pos,source_groups[doc]))
            if ref['kind']=='disposition' and ref['status']=='pending':
                pending_items.append([ref['key'],pos,ref['reason']])
    checks=[]
    for reading,records in sorted(groups.items()):
        independent=len({group for _,group in records})
        reached=len(records)>=min_records or independent>=min_sources
        checks.append([reading,len(records),independent,'进入关系复核' if reached else '继续积累','、'.join(pos for pos,_ in records)])
    files['待复核.md']=('# 需要继续判断的项目\n\n## 候选关系\n\n'
        +f'同一种关系表述累计 {min_records} 条，或出现在 {min_sources} 个独立来源组，进入复核。下表按第二步记录的表述原样分组。审核时逐条核对两端对象、原文措辞和可用谓词。规则出处为《知识蒸馏系统搭建手册》第 8.5 节，第 {anchors["A11"]["line"]} 行。\n\n'
        +table(['第二步记录的表述','条数','独立来源组','本轮处置','原文位置'],checks)
        +'\n## 待核对象与断言\n\n'+table(['对象或断言','原文位置','待核原因'],pending_items))
    if nbook:
        supplied={int(r['doc'].split('-')[1]) for r in manifest if r['source_kind']=='book'}
        originals={int(m[1]) for p in Path(cfg['book_root']).glob('*_章节切分/*.pdf')
                   if (m:=CHAPTER.search(p.stem))}
        if originals-supplied: raise ValueError('有已切分 PDF 缺少章节转写：'+str(sorted(originals-supplied)))
    sample=lambda predicate: next((dict(doc=r['doc'],start=r['start'],end=r['end'],heading=r['heading']) for r in items if predicate(r)),None)
    files['调整记录.json']=js(dict(version=BUILD,baseline=baseline['version'],rule_refs=anchors,
        applied=[
            dict(change='来源登记',before='旧来源清单与自测语料',after='读取第二步已登记文献，核对文本和原 PDF 指纹'+('，核对图书章节名录' if nbook else ''),basis=['A05']),
            dict(change='定位和切分',before='只为 Markdown 标题生成任务',after='篇首纳入，按标题或物理页切分'+('，图书区分节与推定小节' if nbook else ''),witness=[v for v in (sample(lambda r:r['kind']=='inferred_subsection'),sample(lambda r:r['kind']=='page_fallback')) if v],basis=['A14']),
            dict(change='关系复核',before='各篇记录分散',after='按关系表述和独立来源统计到线项目',basis=['A11']),
            dict(change='图文核对',before='图像与说明缺少独立的可用性记录',after='分列图注、实际文件与路径缺口，模型描述排除在证据清单之外',basis=['B10']),
            dict(change='语义覆盖',before='只有未开始标记或篇级产物数',after='逐条回挂已有陈述、候选和待核；另记各段三项复读；输入改变后旧记录重新排队',basis=['A20','B03'])],
        rollback='各次结果保存在 runs/<指纹>。打开相应旧快照可复查当时状态；基线配置保留在 config/workflow-baseline.json。'))
    pagefallback=', '.join(r['doc'] for r in manifest if r['page_fallback']) or '无'
    stats=dict(articles=npaper,chapters=nbook,segments=len(items),lines=sum(r['lines'] for r in manifest),existing_units=nunits,
               linked_claims=count['knowledge_unit'],candidate_relations=count['relation'],pending_dispositions=pending,
               segments_with_records=refs_at,reviewed_segments=done,caption_observations=captions,
               located_image_references=pics['已定位'],unresolved_image_references=pics['待取得图像'],
               bad_references=len(issues),expired_reviews=len(expired),page_fallback=fallback,heading_checks=risky)
    stats['relation_groups_for_review']=sum(row[3]=='进入关系复核' for row in checks)
    files['status.json']=js(stats)
    for kind,filename in [('paper','文献队列.md'),('book','章节队列.md')]:
        data=[]
        for r in manifest:
            if r['source_kind']!=kind:continue
            doc=r['doc'];group=sets[doc]
            data.append([doc,'['+r['title']+'](逐篇/'+doc+'.md)',r['lines'],len(group),
                         sum(len([a for a in x['refs'] if a['kind']=='knowledge_unit']) for x in group),
                         sum(x['review']=='三项已复读' for x in group)])
            view=[]
            for x in group:
                c=Counter(a['kind'] for a in x['refs'])
                view.append([f"L{x['start']}–{x['end']}",' › '.join(x['heading'][1:])[:180],
                             LABELS[x['kind']],c['knowledge_unit'],c['relation'],len(x['figures']),x['review']])
            detail=[]
            for x in group:
                if x.get('outcomes'):
                    detail+=['\n## L'+str(x['start'])+' 三项复读记录\n']
                    for k,label in [('knowledge_unit','知识元'),('relation','关系'),('figure_evidence','示例图')]:
                        o=x['outcomes'][k];detail.append(f"- {label}　{o['reason']}")
                        detail += [f"  - L{w['line']}　{w['quote']}" for w in o['witnesses']]
            for x in group:
                for ref in x['refs']:
                    if ref['kind']=='knowledge_unit':
                        card=Path(cfg['paper_batch'])/'03-knowledge'/(ref['ku']+'.md')
                        detail.append(f"- L{ref['line']}　{ref['statement']}　[知识卡](<{card.as_posix()}>)")
                    elif ref['kind']=='relation':
                        detail.append(f"- L{ref['line']}　候选关系　{ref['key']}。{ref['reason']}")
                    else:
                        detail.append(f"- L{ref['line']}　{ref['key']}（{ref['status']}）。{ref['reason']}")
            sources='[打开带行号的转写文本](<'+Path(r['path']).as_posix()+'>)'
            if r['original_pdf']:
                sources+='　·　[核图用原 PDF](<'+Path(r['original_pdf']).as_posix()+'>)'
            files['逐篇/'+doc+'.md']='# '+r['title']+'\n\n'+sources+'\n\n'+table(['原文行段','标题路径','结构识别','已有陈述','关系候选','图像线索行','阅读状态'],view)+'\n'+'\n'.join(detail)
        files[filename]='# '+filename[:-3]+'\n\n点标题可查看逐段任务。段数包括篇首、参考文献和需要辨认的标题。\n\n'+table(['编号','来源','文本行','阅读段','已有陈述','已复读段'],data)
    batch_name=cfg.get('batch_label') or Path(cfg['paper_batch']).name
    inputs=f'{batch_name} {npaper} 篇文献'+(f'与{Path(cfg["book_root"]).name}的 {nbook} 个正文章节' if nbook else '')
    book_link='　·　[章节队列](章节队列.md)' if nbook else ''
    book_row='| 图书转写常把章内的节和小节写在同一标题层 | 取目录中的章号为根；有中点的标题开节，普通二级标题归入最近的节并标记推定；疑似版面杂字留作结构核对。 | [章节队列](章节队列.md) |\n' if nbook else ''
    if not nbook:
        del files['章节队列.md']
    files['本次调整.md']=f"""# 第三步工作流调整

{inputs}共 {stats['lines']:,} 行，已逐行分配到 {len(items):,} 个阅读段。每段包含原文起止行、标题路径、知识元线索、关系线索、插图线索和复读状态。

[文献队列](文献队列.md){book_link}　·　[待复核](待复核.md)　·　[结构化统计](status.json)

| 实际遇到的问题 | 已启用的处理方式 | 复核入口 |
|---|---|---|
| 论文开头有书目信息或重复题名，部分转写只有物理页 | 保留篇首，过滤重复文档标头；无 Markdown 标题时按真实页界切分并注明粒度。当前 {pagefallback} 共 {fallback} 个页级段。 | [文献队列](文献队列.md) |
{book_row}| 既有知识卡只证明个别句子已经提取 | 按来源、版本和真实行号回挂 {count['knowledge_unit']} 条陈述、{count['relation']} 条候选关系。另有 {pending} 项待核。 | [逐段台账](sections.jsonl) |
| 候选关系分散在各篇文献 | 按同一表述累计记录数和独立来源组，按手册第 8.5 节计算复核门槛。 | [待复核项目](待复核.md) |
| 转写文字、图注和图片文件的可靠程度不同 | 图注逐行登记，图像引用核查本地路径。有版面清单时保留其原始图注、脚注和页码；模型图像说明共 {model} 行，仅随原文保留。 | [图示清单](figures.jsonl) |
| 修改来源或重跑后，旧结论可能被误用 | 根据文本指纹与关联数据重新核对。版本不符的旧证据停止回挂，已审段变更则重新排队；旧快照保留。 | [异常清单](exceptions.json) |

目前有 {refs_at} 个阅读段挂有第二步记录，{done} 段有明确的三项复读记录。其余段落保留待复读状态。图像侧共识别 {captions} 条图注线索行，{pics['已定位']} 个本地图像引用有对应文件，{pics['待取得图像']} 个引用在转写目录缺少对应图片。可以回到已登记的原 PDF 核图。标题性质待核的阅读段共 {risky} 个。

**处理顺序**　先处理来源版本异常，再核对当前篇的标题边界和图像线索。逐段阅读后分别登记知识元、关系和示例图的发现或具体的无发现理由。涉及卡片或谓词的裁决交回第二步；类型调整留到第四步。本次使用原批次的类型体系，流程不自动放行关系或改写证据状态。
"""
    return files

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config',type=Path,default=HERE/'配置.json')
    ap.add_argument('--out',type=Path,default=HERE)
    ap.add_argument('--check',action='store_true',help='从原始输入重算并核对当前快照')
    opts=ap.parse_args(); cfg=read(opts.config)
    reviews=opts.config.parent/cfg['reviews']
    files=render(cfg,read(reviews))
    snapshot=sha(''.join(k+'\0'+sha(v.encode()) for k,v in sorted(files.items())).encode())[:16]
    out=opts.out.resolve();dest=out/'runs'/snapshot
    def verify():
        for name,text in files.items():
            file=dest/name
            if not file.is_file() or file.read_text('utf8')!=text:
                raise ValueError('快照缺失或与输入不符 '+str(file))
    links=['本次调整','文献队列','待复核']+(['章节队列'] if '章节队列.md' in files else [])
    pointer='# 工作流当前结果\n\n'+'　·　'.join(f'[{label}](runs/{snapshot}/{label}.md)' for label in links)+'\n'
    if opts.check:
        verify()
        if (out/'工作台.md').read_text('utf8')!=pointer: raise ValueError('当前入口已过期')
    else:
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                tree=Path(tmp)/'next';tree.mkdir()
                for name,text in files.items():
                    f=tree/name;f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text,encoding='utf8')
                try: tree.rename(dest)
                except OSError:
                    if not dest.is_dir(): raise
        verify()
        with tempfile.NamedTemporaryFile('w',dir=out,delete=False,encoding='utf8') as f:
            f.write(pointer);name=f.name
        os.replace(name,out/'工作台.md')
    print(snapshot,files['status.json'])
if __name__=='__main__':
    main()

