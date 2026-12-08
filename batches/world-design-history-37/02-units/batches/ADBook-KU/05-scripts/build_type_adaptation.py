# -*- coding: utf-8 -*-
"""Build the step-1 type adaptation for ADBook-KU from the kds-15 registry plus
curated, evidence-anchored judgments. Every anchor is resolved from the real
source line, so the quote cannot drift from disk.

No knowledge unit is created here. No type/field is invented: type definitions
come from 01-types/registry/kds-15.json (itself extracted from the manual with
source refs), field specs are either quoted from the manual or marked
`not_stated_in_source`.
"""
import json, os, re, datetime

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(BATCH, "..", "..", ".."))
REG = os.path.join(ROOT, "01-types", "registry")
SRC = os.path.join(BATCH, "02-sources")

kds = json.load(open(os.path.join(REG, "kds-15.json"), encoding="utf-8"))
info8 = json.load(open(os.path.join(REG, "info-ku-8.json"), encoding="utf-8"))
book_index = json.load(open(os.path.join(BATCH, "04-processing", "book-index.json"), encoding="utf-8"))
anchors_raw = json.load(open(os.path.join(BATCH, "04-processing", "type-anchors.json"), encoding="utf-8"))

# ---------------------------------------------------------------- anchor helpers
_cache = {}


def lines_of(fn):
    if fn not in _cache:
        _cache[fn] = open(os.path.join(SRC, fn), encoding="utf-8").read().split("\n")
    return _cache[fn]


def anchor(fn, line, must, kind="support"):
    arr = lines_of(fn)
    if line < 1 or line > len(arr):
        raise SystemExit(f"line out of range: {fn}:{line}")
    text = arr[line - 1].strip()
    if must not in text:
        raise SystemExit(f"signature not found at {fn}:{line} -> {text[:60]}")
    return {"file": fn, "line": line, "quote": text, "kind": kind}


# ---------------------------------------------------------------- curated adaptation
TYPES = [
    dict(
        label="人物", applicability="适用",
        reason="全书以人物为叙事主轴：人名索引可解析出 232 条词条行；正文与图注以‘姓名（原文，生卒）’体例给出可指认的自然人与实质陈述。",
        boundary=["同名不同人须消歧：书中两位‘伯纳德’（Oliver Bernard 与 Lucian Bernhard）、两位‘勃兰特’（Edgar Brandt 与 Marianne Brandt）分别立卡，不合并。",
                  "图注中的收藏机构人员、摄影师不自动成为人物卡，除非正文有实质陈述。"],
        scale="人名索引 232 条（脚本解析 book-index.json；含 Art Deco 等 2 条主题词条，去重姓氏 224，至少 4 组同姓异人）",
        anchors=[("ADB02.md", 13, "拉普拉德"), ("ADB04.md", 129, "卡特"), ("ADB06.md", 211, "生于隆高"),
                 ("ADB08.md", 48, "梅耶"), ("ADB07.md", 44, "阿伦斯")],
        extra_note="",
    ),
    dict(
        label="家族", applicability="边缘",
        reason="书中出现‘洛克菲勒家族’等亲缘群体表述，但无一处以家族为对象展开谱系、婚姻或继承；多数‘家族’是‘家族生意/家族企业’的普通名词。",
        boundary=["只有成员资格由血缘/婚姻决定、且来源对该群体有实质陈述时才建卡；‘家族企业’不是家族。",
                  "洛克菲勒家族若建卡，只能写书中确有的地产经营与贷款担保，不得补写族谱。"],
        scale="关键词命中 12 处、去重 11 条；其中仅‘洛克菲勒家族’是可用亲缘群体（ADB07:354）",
        anchors=[("ADB07.md", 354, "洛克菲勒家族"), ("ADB05.md", 197, "家族生意", "counter"),
                 ("ADB06.md", 1044, "家族企业", "counter")],
        extra_note="默认不启用；是否建 1 张 context 级卡待定。",
    ),
    dict(
        label="机构", applicability="适用",
        reason="设计史的组织主体密集：制造联盟、生产同盟、包豪斯、博物馆、协会、公司、工场均有章程性身份与活动陈述。",
        boundary=["‘包豪斯设计学院’（机构）与‘包豪斯学派’（文化/思潮）分开；带‘学院/学校’判机构，带‘学派/风格’判文化。",
                  "‘现藏于××博物馆’是作品的收藏地，不能把整句片段当作机构名建卡。",
                  "公司、工场只有出现名称与活动时才立卡；‘一家陶瓷公司’这类匿名指称不立卡。"],
        scale="具名机构抽样核实 5 个；原始关键词命中 505 处（含大量收藏地片段，不可直接计数）",
        anchors=[("ADB05.md", 140, "德意志制造联盟的建立"), ("ADB06.md", 174, "维也纳生产同盟"),
                 ("ADB08.md", 48, "包豪斯设计学院"), ("ADB07.md", 169, "大都会艺术博物馆"),
                 ("ADB06.md", 403, "陶瓷公司")],
        extra_note="",
    ),
    dict(
        label="政治主体", applicability="边缘",
        reason="法国政府、德国政府、纳粹政府作为政策与资助主体被反复提及，但作者把他们当背景条件，未展开统治结构、立法或财政细节。",
        boundary=["只有行使立法/征税/司法/外交/行政强制者才判政治主体；‘法国装饰艺术协会’是机构，不是政治主体。",
                  "‘纳粹’在书中指 1930 年代德国国家机器，可作政治主体；‘纳粹时期’是年代限定，不是对象。"],
        scale="关键词命中 77 处（政府/共和国/帝国/王国/纳粹/议会/联邦），去重 72 条；可立卡对象约 3 个（法国政府、德国政府、纳粹政府）",
        anchors=[("ADB05.md", 69, "法国政府"), ("ADB05.md", 142, "德国政府"), ("ADB06.md", 83, "纳粹政府")],
        extra_note="默认不启用；若启用仅作 context 角色。",
    ),
    dict(
        label="文明", applicability="不适用",
        reason="书中的‘文明’都是泛指（古典文明、古代文明、工业文明），没有把某个文明当作有边界、有实质陈述的建档对象。",
        boundary=["‘工业文明’是社会形态描述，不满足‘已进入国家阶段的最大社会文化单位’，不得立卡。",
                  "若后续章节把‘古埃及文明’作为整体论述对象，可回补；本册文本不支持。"],
        scale="关键词命中 47 处，全部为泛指用法（抽样核实 2 处）",
        anchors=[("ADB04.md", 103, "古典文明", "counter"), ("ADB04.md", 123, "古代文明", "counter")],
        extra_note="",
    ),
    dict(
        label="文化", applicability="适用",
        reason="本书就是一场文化运动史：装饰艺术运动、新艺术运动、工艺美术运动、哈勒姆文艺复兴、爵士乐、未来主义、立体主义、风格派等，都是有共享实践、无固定组织边界的形态。",
        boundary=["‘装饰艺术运动’作为本书总对象只建 1 张主干卡；各国变体（美国、南非、上海）优先作为该卡的关系/比较，不各自另立同名文化卡。",
                  "思潮若有明确发起人与宣言（未来主义），仍判文化而非机构；其组织（如‘未来主义画派’）不另立机构，除非有章程性实体。",
                  "‘爵士风格’是比喻性描述，不单独立卡；‘爵士乐’才是文化对象。"],
        scale="关键词命中 579 处、去重 477 条；本书可立卡的文化对象约 8–12 个（抽样 5 个）",
        anchors=[("ADB02.md", 7, "装饰艺术运动"), ("ADB07.md", 341, "哈勒姆文艺复兴"),
                 ("ADB04.md", 238, "未来主义"), ("ADB06.md", 562, "风格派"), ("ADB06.md", 121, "现代自由主义")],
        extra_note="",
    ),
    dict(
        label="地点", applicability="适用",
        reason="城市与地区是本书地域展开章节的组织单位：巴黎、纽约、上海、约翰内斯堡、巴格达、悉尼等都有可‘在……之内’定位的空间身份与历史语境。",
        boundary=["国家（法国、德国、美国）在本书多数语境是政治/文化主体而非地理实体；只有讨论地理范围时才判地点，且不与‘法国政府’混同。",
                  "‘哈勒姆’既是地名又是运动名：地名卡与‘哈勒姆文艺复兴’文化卡分开。"],
        scale="城市/地区白名单命中 760 处、50 个地名；本书可立卡的地点约 20–30 个",
        anchors=[("ADB02.md", 13, "巴黎"), ("ADB06.md", 926, "巴格达"), ("ADB06.md", 828, "上海"),
                 ("ADB06.md", 1066, "约翰内斯堡")],
        extra_note="",
    ),
    dict(
        label="建筑", applicability="适用",
        reason="建筑是本书第一大类对象：摩天楼、别墅、教堂、校舍、饭店、电影院、市政厅均有年代、材料、结构与装饰特征的实质陈述。",
        boundary=["建筑＝被建造、不可移动、可进入；书桌、橱柜、胸针判作品。",
                  "博览会中的‘玛雅神庙（复制品）’是为展览搭建的仿建物，按建筑处理但在卡片中注明‘复制品/临时建造’，不冒充原址遗构。",
                  "‘洛克菲勒中心’是建筑群，按一个建筑对象立卡，其 19 栋单体在卡内列名，不拆成 19 张卡（除非某栋有独立实质陈述）。"],
        scale="图注 497 条中建筑类占相当比例；具名建筑抽样核实 5 个（克莱斯勒大楼、萨伏伊别墅、落水山庄、华懋饭店、洛克菲勒中心）",
        anchors=[("ADB07.md", 337, "克莱斯勒大楼"), ("ADB08.md", 320, "萨伏伊别墅"),
                 ("ADB07.md", 539, "落水山庄"), ("ADB06.md", 798, "华懋饭店"), ("ADB07.md", 490, "洛克菲勒中心")],
        extra_note="",
    ),
    dict(
        label="作品", applicability="适用",
        reason="家具、金属器、珠宝、招贴、雕塑、织物、装帧等可移动制品在本书以图注＋正文双重描述，材料、技法、尺寸、收藏地齐备。",
        boundary=["作品与出版物：书籍的‘装帧’作为作品（工艺、材料、纹样），书籍本身作为出版物；《巴瑟萨》若建卡须二选一并在卡内说明。",
                  "作品与建筑：建筑不可移动，不判作品。",
                  "同一作品的多件/系列（如卡地亚圣甲虫胸针 1924、1925）分卡，不合并为‘系列卡’。"],
        scale="全书 497 条图注，绝大多数指向作品或建筑；可立卡作品约 300+（需第二步逐条判读）",
        anchors=[("ADB04.md", 481, "装饰屏"), ("ADB07.md", 44, "削肉器"),
                 ("ADB06.md", 857, "橱柜"), ("ADB07.md", 176, "电镀镍")],
        extra_note="",
    ),
    dict(
        label="出版物", applicability="适用",
        reason="杂志与著作是本书传播史的关键证据：《新精神》《多穆斯》《时尚》《风格》《走向新建筑》均有创刊、主持者、宗旨与影响陈述。",
        boundary=["杂志、期刊、书籍判出版物；单篇招贴、封面画判作品（《时尚》1925 年 1 月号封面是作品，杂志本身是出版物）。",
                  "《多穆斯》与《风格》两份杂志分卡，不因同一主编合并。",
                  "出版社（上海辞书出版社等）是机构，不是出版物。"],
        scale="出版物抽样核实 4 个；书中提及的期刊/著作 ≥10 种",
        anchors=[("ADB08.md", 242, "《新精神》"), ("ADB08.md", 452, "《多穆斯》"), ("ADB09.md", 15, "《时尚》")],
        extra_note="",
    ),
    dict(
        label="档案", applicability="不适用",
        reason="本书是二次叙述的艺术史著作，未以未刊手稿、信札、档案为论述对象；‘档案’一词仅偶作泛称。",
        boundary=["不得把书中引用的著作、图册当作档案；已刊出版物一律判出版物。",
                  "若后续补充作者手稿/书信材料，再启用本类。"],
        scale="关键词命中 5 处、去重 1 条，均为泛称",
        anchors=[],
        extra_note="本册文本无档案对象，第二步不建卡。",
    ),
    dict(
        label="术语", applicability="适用",
        reason="本书沿用‘黑体词条’体例（阅读说明第 2 条），书中对玻璃画、假空间/反空间、摩天家具、模数、流线型等词给出定义、来源与用法。",
        boundary=["术语＝可下定义、指向一个具体词；‘机械美学观’需多个术语才能说清，判观念。",
                  "同一词的中外文并置（玻璃画/Verre églomisé）作为同一术语的原文与译名，不拆两卡。",
                  "‘装饰艺术’作为词名（term）与作为运动（culture）分属两类，不互相替代。"],
        scale="引号词与词条式标题命中 1018 处（噪声高）；可立卡术语约 30–50 个（抽样 5 个）",
        anchors=[("ADB04.md", 540, "玻璃画"), ("ADB04.md", 396, "假空间"), ("ADB08.md", 545, "摩天家具"),
                 ("ADB04.md", 491, "流线型"), ("ADB08.md", 314, "模数")],
        extra_note="",
    ),
    dict(
        label="观念", applicability="适用",
        reason="本书反复以‘观’‘主义’‘原则’组织论证：机械美学观、艺术与技术的新统一、历史现代主义、功能主义等，都是需一个以上术语才能说清的思想整体。",
        boundary=["观念与术语：单个可定义词判术语（流线型），成体系的主张判观念（机械美学观）。",
                  "观念与文化：有共享实践与人群的形态判文化（未来主义），偏理论纲领的判观念（历史现代主义）。二者交叉时以‘是否以主张为核心’裁定，并在卡内互链。"],
        scale="关键词命中 615 处、去重 520 条；可立卡观念约 8–15 个（抽样 4 个）",
        anchors=[("ADB08.md", 46, "艺术与技术的新统一"), ("ADB06.md", 123, "历史现代主义"),
                 ("ADB06.md", 607, "功能主义"), ("ADB07.md", 317, "机械美学")],
        extra_note="",
    ),
    dict(
        label="事件", applicability="适用",
        reason="博览会、展览、战争、考古发现是本书分期与因果链的节点，均有一次性的时间、地点、参与者与结果。",
        boundary=["‘1925 年巴黎国际博览会’是一个事件；‘法国装饰艺术协会’是其组织者（机构），不合并。",
                  "‘第二次世界大战’跨度长，按阶段拆分与否是建模判断，须在卡内写明采用的分期。",
                  "‘装饰艺术运动’是文化不是事件；不得把运动整体当事件立卡。"],
        scale="关键词命中 280 处、去重 105 条；可立卡事件约 10–15 个（抽样 4 个）",
        anchors=[("ADB06.md", 232, "大英帝国展览会"), ("ADB06.md", 1066, "南非帝国展览会"),
                 ("ADB02.md", 48, "殖民地博览会"), ("ADB05.md", 69, "法国政府号召")],
        extra_note="",
    ),
    dict(
        label="工序", applicability="适用",
        reason="本书对金属、漆、玻璃、皮革工艺有可复述的步骤与材料：氧乙炔熔接＋电镀、轧凹、玻璃背绘与蚀刻、髹涂研磨。",
        boundary=["工序＝可重复、有角色与步骤；单件作品的‘材质’描述不构成工序卡。",
                  "‘玻璃画’既是术语（词条）又含工序（背绘、填色、蚀刻、镀金）；术语卡与工序卡分开，互链。",
                  "工厂化批量生产（如霍巴特公司 1944 年量产削肉器）可作为工序/生产组织证据，但不据此新造‘生产’类型。"],
        scale="关键词命中 176 处、去重 164 条；可立卡工序约 8–12 个（抽样 3 个）",
        anchors=[("ADB04.md", 28, "轧凹"), ("ADB04.md", 481, "氧乙炔"), ("ADB04.md", 542, "蚀刻工艺")],
        extra_note="",
    ),
]

# ---------------------------------------------------------------- field specs
kds_obs = {o["label_zh"]: o for o in kds.get("type_field_observations", [])}
INFO_MAP = {
    "人物": "person", "机构": "institution", "地点": "place", "作品": "work",
    "出版物": "publication", "术语": "term", "工序": "procedure", "事件": "event",
}
info_counts = {k: len(v) for k, v in info8.get("type_fields", {}).items()}


def first_ref(item):
    refs = item.get("source_refs") or []
    if not refs:
        return None
    r = refs[0]
    return {"path": r["path"], "line": r["line"], "quote": r["quote"]}


registry_types = {t["label_zh"]: t for t in kds["types"]}
out_types = []
for spec in TYPES:
    reg = registry_types[spec["label"]]
    obs = kds_obs.get(spec["label"])
    field_spec = {
        "system": "kds-15",
        "status": "stated_in_source" if obs else "not_stated_in_source",
        "field_count": int(obs["field_count"]) if obs else None,
        "core_fields": obs["core_fields"] if obs else None,
        "ref": first_ref(obs) if obs else None,
        "note": None if obs else "手册 5.5 只给出 5 类的字段数与核心字段；本类未列，按内容五节填写，字段需求进第四步缺口池。",
    }
    cross = None
    if spec["label"] in INFO_MAP:
        t = INFO_MAP[spec["label"]]
        cross = {"system": "info-ku-8", "type": t, "field_count": info_counts.get(t),
                 "ref": {"path": "知识元分析/INFO-KU/知识元内容与字段详细说明.md",
                         "line": 211, "quote": "## 6. 八类核心内容字段逐项说明"}}
    out_types.append({
        "label_zh": spec["label"],
        "id": reg.get("id"),
        "id_status": reg.get("id_status"),
        "question": reg.get("question"),
        "admission_test": reg.get("admission_test"),
        "admission_ref": first_ref(reg),
        "applicability": spec["applicability"],
        "applicability_reason": spec["reason"],
        "boundary_rules": spec["boundary"],
        "field_spec": field_spec,
        "cross_reference": cross,
        "anchors": [anchor(*a) for a in spec["anchors"]],
        "anchor_count": len(spec["anchors"]),
        "scale_note": spec["scale"],
        "note": spec["extra_note"],
    })

# ---------------------------------------------------------------- book metadata
chapters = []
for fn in sorted(anchors_raw["chapters"]):
    ch = anchors_raw["chapters"][fn]
    chapters.append({"id": fn[:-3], "file": fn, "title": ch["title"], "lines": ch["lines"]})

coverage = {"适用": 0, "边缘": 0, "不适用": 0}
for t in out_types:
    coverage[t["applicability"]] += 1

doc = {
    "batch_id": "ADBook-KU",
    "stage": "step-1-type-adaptation",
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "book": {
        "title_zh": "装饰艺术运动 ART DECO",
        "creator": "高兵强 等著",
        "publisher": "上海辞书出版社",
        "edition": "2012年2月第1版",
        "isbn": "978-7-5326-3615-0",
        "source_note": "由两份 MinerU 解析稿合并、按原书体例切分为 10 个文件（ADB01–ADB10），合计 497 幅图注。",
        "chapters": chapters,
    },
    "system_choice": {
        "proposed": "kds-15",
        "status": "pending_user_confirmation",
        "why": "本书的对象包含建筑（摩天楼、别墅、教堂、校舍）与运动/思潮（装饰艺术运动、历史现代主义），kds-15 是四套规范中唯一同时设有‘建筑’与‘文化/观念’类型的体系；info-ku-8 无建筑类，建筑只能被塞进‘作品/地点’，会破坏类型边界。",
        "alternatives": [
            {"system_id": "info-ku-8",
             "tradeoff": "字段最完整（8 类共 161 条字段定义），但无建筑、文化、观念三类；本书约 300 条建筑相关图注将无法归类。"},
            {"system_id": "pnp-9",
             "tradeoff": "9 类含 family/archive，字段用中文分组描述、无英文机器字段名；不含建筑、文化、观念。"},
            {"system_id": "wf-v4.0-8",
             "tradeoff": "8 类 + 4 类结构节点，字段为正文提示而非清单；不含建筑、文化、观念。"},
        ],
        "field_layer": {
            "status": "pending_user_authorization",
            "problem": "kds-15 手册只给出 5 类（人物 21、机构 12、作品 20、术语 13、观念 18）的字段数与核心字段；建筑、文化、地点、出版物、事件、工序 6 类无字段规范。info-ku-8 对这 6 类中的 4 类（地点 16、出版物 26、事件 17、工序 19）有完整字段，但它是另一套体系。",
            "options": [
                {"id": "A", "label": "只用 kds-15 字段",
                 "detail": "有规范的 5 类照写；其余 6 类按内容五节（描述/知识主体/来源语境/评价与争议/关系）填写，字段名待第四步缺口池审查。不跨体系。"},
                {"id": "B", "label": "kds-15 分类 + info-ku-8 字段层（推荐）",
                 "detail": "分类用 kds-15（含建筑/文化/观念），字段层借用 info-ku-8 的 8 类字段字典；建筑、文化、观念 3 类仍无字段规范，按内容五节。需你显式授权跨体系借用，属体系间映射，不合并注册表。"},
                {"id": "C", "label": "改用 info-ku-8 单体系",
                 "detail": "字段完整、无跨体系问题；代价是建筑只能并入作品或地点，文化/观念无类可归，本书类型适配会失真。"},
            ],
            "recommendation": "B",
        },
    },
    "type_adaptation": out_types,
    "coverage": {
        "total_types": len(out_types),
        "适用": coverage["适用"], "边缘": coverage["边缘"], "不适用": coverage["不适用"],
        "active_labels": [t["label_zh"] for t in out_types if t["applicability"] == "适用"],
        "marginal_labels": [t["label_zh"] for t in out_types if t["applicability"] == "边缘"],
        "na_labels": [t["label_zh"] for t in out_types if t["applicability"] == "不适用"],
    },
    "gaps": [
        {"id": "G1", "kind": "missing_field_spec", "objects": ["建筑", "文化", "观念"],
         "note": "kds-15 与 info-ku-8 都没有给出这三类的字段清单；第二步建卡前必须裁定字段，否则会出现自造字段。",
         "route": "step-4 类型边界审查 / 用户裁定"},
        {"id": "G2", "kind": "cross_system_field_layer", "objects": ["地点", "出版物", "事件", "工序"],
         "note": "这 4 类在 kds-15 无字段、在 info-ku-8 有完整字段；是否借用需授权。",
         "route": "用户裁定（field_layer.options）"},
        {"id": "G3", "kind": "type_boundary", "objects": ["建筑 vs 作品（复制品/临时展馆）"],
         "note": "书中‘玛雅神庙（复制品）’‘1925 年博览会各国展馆’既像建筑又像展陈作品；本文件给了临时规则，需在第四步固化。",
         "route": "step-4"},
        {"id": "G4", "kind": "same_name_disambiguation", "objects": ["伯纳德×2", "勃兰特×2", "霍夫曼×2"],
         "note": "人名索引内同姓异人至少 4 组；第二步必须按原文全名与生卒消歧，不得按中文名合并。",
         "route": "step-2 建卡规则"},
    ],
    "no_fabrication": {
        "type_source": "01-types/registry/kds-15.json（源自《知识蒸馏系统搭建手册(1).md》，逐条带 line+quote）",
        "anchor_rule": "每个锚点的 quote 均由脚本从 02-sources 对应行原样读取，不是手抄。",
        "not_done": ["未建任何知识元卡", "未判定任何具体对象属于哪一类", "未新增类型、未新增字段名", "未改动 01-types 注册表与 active-types.json"],
    },
}

with open(os.path.join(BATCH, "01-rules", "type-adaptation.json"), "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- markdown report
L = []
A = L.append
A("# 《装饰艺术运动》知识元类型适配 · 第一步")
A("")
A("> 批次：`ADBook-KU`　对象：高兵强等著《装饰艺术运动 ART DECO》（上海辞书出版社，2012，ISBN 978-7-5326-3615-0）")
A("> 文本：两份 MinerU 解析稿合并后按原书体例切分的 10 个文件（ADB01–ADB10），497 条图注")
A(f"> 生成：{doc['generated_at']}　规范：`01-types/registry/kds-15.json`（15 类，逐条带手册行号）")
A("")
A("## 0. 一句话结论")
A("")
A("全书 15 类中 **11 类适用、2 类边缘（家族/政治主体）、2 类不适用（文明/档案）**；"
  "建议以 `kds-15` 作分类体系（唯一含建筑、文化、观念三类），字段层是否借用 `info-ku-8` 需你授权。**本步未建任何知识元卡。**")
A("")
A("## 1. 适配口径")
A("")
A("- **适配的是类型，不是对象**：只判定“本书有没有这类对象、按什么边界判、要写哪些字段”，不判定“某某属于哪一类”。")
A("- **类型定义不改写**：15 类的名称、提问、准入测试全部取自手册原文（见每条 `admission_ref` 的 `line + quote`）。")
A("- **字段不臆造**：手册写了的照录（人物 21、机构 12、作品 20、术语 13、观念 18）；没写的标 `not_stated_in_source`，不按常识补。")
A("- **证据可复现**：每条锚点由脚本从原文对应行读取整行，校验器逐条回磁盘比对。")
A("")
A("## 2. 十五类适配总表")
A("")
A("| # | 类型 | 准入测试（手册原文） | 本书适配 | 字段规范 | 锚点 |")
A("|---|---|---|---|---|---|")
for i, t in enumerate(out_types, 1):
    fs = "kds 未载" if t["field_spec"]["status"] != "stated_in_source" else f"kds {t['field_spec']['field_count']}"
    if t["field_spec"]["status"] != "stated_in_source" and t["cross_reference"]:
        fs += f"（info {t['cross_reference']['field_count']}）"
    idtxt = f"（{t['id']}）" if t["id"] else "（id 未载）"
    A(f"| {i} | {t['label_zh']}{idtxt} | {t['admission_test']} | **{t['applicability']}** | {fs} | {t['anchor_count']} |")
A("")
A("## 3. 逐类适配")
A("")
for t in out_types:
    A(f"### {t['label_zh']}（{t['applicability']}）")
    A("")
    A(f"- **准入**：{t['admission_test']}（手册 L{t['admission_ref']['line']}）")
    A(f"- **判断**：{t['applicability_reason']}")
    A(f"- **规模线索**：{t['scale_note']}")
    if t["field_spec"]["status"] == "stated_in_source":
        A(f"- **字段**：{t['field_spec']['field_count']} 项，核心为“{t['field_spec']['core_fields']}”（手册 L{t['field_spec']['ref']['line']}）")
    elif t["cross_reference"]:
        A(f"- **字段**：kds-15 手册未给出该类字段；`info-ku-8` 有 {t['cross_reference']['field_count']} 个字段（另一体系，未合并，借用需授权）。")
    else:
        A("- **字段**：两套规范均未给出该类字段；按内容五节（描述/知识主体/来源语境/评价与争议/关系）填写，字段需求进第四步缺口池。")
    if t["cross_reference"]:
        A(f"- **对照**：`info-ku-8` 有对应类 `{t['cross_reference']['type']}`，{t['cross_reference']['field_count']} 个字段（另一体系，未合并）")
    if t["boundary_rules"]:
        A("- **边界规则**：")
        for b in t["boundary_rules"]:
            A(f"  - {b}")
    if t["anchors"]:
        A("- **原文锚点**：")
        for a in t["anchors"]:
            q = a["quote"]
            q = q if len(q) <= 120 else q[:118] + "……"
            mark = "（反例）" if a.get("kind") == "counter" else ""
            A(f"  - `{a['file']}:{a['line']}`{mark}　{q}")
    if t["note"]:
        A(f"- **备注**：{t['note']}")
    A("")
A("## 4. 字段层：两套规范的覆盖与缺口")
A("")
A("| 类型 | kds-15 字段 | info-ku-8 字段 | 第二步处置 |")
A("|---|---|---|---|")
for t in out_types:
    k = f"{t['field_spec']['field_count']} 项" if t["field_spec"]["status"] == "stated_in_source" else "未载"
    c = f"{t['cross_reference']['field_count']} 项" if t["cross_reference"] else "无对应类"
    if t["applicability"] == "不适用":
        ok = "不启用"
    elif t["applicability"] == "边缘":
        ok = "默认不启用"
    elif t["field_spec"]["status"] == "stated_in_source":
        ok = "可"
    elif t["cross_reference"]:
        ok = "需授权后借用"
    else:
        ok = "需先裁定字段"
    A(f"| {t['label_zh']} | {k} | {c} | {ok} |")
A("")
A("## 5. 需要你裁决的三件事")
A("")
A("1. **分类体系**：是否以 `kds-15` 为生效基线（本文件 `system_choice.status = pending_user_confirmation`）。")
A("2. **字段层**：是否授权“kds-15 分类 + info-ku-8 字段”的跨体系映射（推荐 B），或只用 kds-15 自有字段（A）。")
A("3. **边缘两类**：家族（仅洛克菲勒家族）、政治主体（法国/德国/纳粹政府）是否建 context 级卡，还是只作关系端点。")
A("")
A("## 6. 复现与校验")
A("")
A("```bash")
A("python -X utf8 05-scripts/scan_type_anchors.py    # 机械锚点扫描（原始命中，含噪声）")
A("python -X utf8 05-scripts/parse_book_index.py     # 解析人名索引/插图索引")
A("python -X utf8 05-scripts/build_type_adaptation.py")
A("python -X utf8 05-scripts/validate_type_adaptation.py   # 必须 PASS")
A("```")
A("")
A("## 7. 附：机械锚点分布（原始命中，含噪声）")
A("")
A("下表是正则命中的**原始次数**，不是知识元数：机构、术语等类的命中含大量片段与泛称。它只用来判断“哪一章承载哪类对象”。")
A("")
A("| 章 | 人物 | 建筑 | 作品 | 事件 | 出版物 | 术语 |")
A("|---|---:|---:|---:|---:|---:|---:|")
for fn in sorted(anchors_raw["chapters"]):
    row = [str(anchors_raw["types"][t]["per_chapter"].get(fn, 0))
           for t in ("person", "building", "work", "event", "publication", "term")]
    A(f"| {fn[:-3]} | " + " | ".join(row) + " |")
A("| **合计** | " + " | ".join(str(anchors_raw["types"][t]["raw_hits"])
                              for t in ("person", "building", "work", "event", "publication", "term")) + " |")
open(os.path.join(BATCH, "TYPE-ADAPTATION.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("types:", len(out_types), "coverage:", coverage)
print("anchors:", sum(t["anchor_count"] for t in out_types))
