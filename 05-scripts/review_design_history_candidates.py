"""Create a reviewed candidate shortlist and a cross-system boundary queue."""
from collections import Counter
import hashlib
import json
from pathlib import Path

BATCH = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((BATCH / "02-sources/design-history-16/source-manifest.json").read_text(encoding="utf-8-sig"))
DESKTOP = Path.home() / "Desktop"
OUT = BATCH / "03-knowledge/candidates/design-history-16"
REPORT = BATCH / "04-processing/reports/design-history-16/step-2-discovery"
REGISTRY = BATCH / "01-rules/design-history-16/registry"

SYSTEM_IDS = ("kds-15", "info-ku-8", "pnp-9", "wf-v4.0-8")
TYPE_OPTIONS = {
    "person": {
        "kds-15": ["人物"], "info-ku-8": ["person"], "pnp-9": ["person"], "wf-v4.0-8": ["person"],
    },
    "institution": {
        "kds-15": ["机构", "政治主体"], "info-ku-8": ["institution"], "pnp-9": ["institution"],
        "wf-v4.0-8": ["institution"],
    },
    "place": {
        "kds-15": ["地点"], "info-ku-8": ["place"], "pnp-9": ["place"], "wf-v4.0-8": ["place"],
    },
    "publication": {
        "kds-15": ["出版物"], "info-ku-8": ["publication"], "pnp-9": ["archive (仅文献/档案形态)"],
        "wf-v4.0-8": ["publication"],
    },
    "archive": {
        "kds-15": ["档案"], "info-ku-8": [], "pnp-9": ["archive"], "wf-v4.0-8": [],
    },
    "work": {
        "kds-15": ["作品"], "info-ku-8": ["work"], "pnp-9": ["work"], "wf-v4.0-8": ["work"],
    },
    "building": {
        "kds-15": ["建筑"], "info-ku-8": [], "pnp-9": ["place (含建筑空间)"], "wf-v4.0-8": [],
    },
    "term_or_concept": {
        "kds-15": ["术语", "观念"], "info-ku-8": ["term"], "pnp-9": ["term"], "wf-v4.0-8": ["term"],
    },
    "culture_or_movement": {
        "kds-15": ["文化"], "info-ku-8": [], "pnp-9": [], "wf-v4.0-8": [],
    },
    "procedure": {
        "kds-15": ["工序 (英文 id 未载)"], "info-ku-8": ["procedure"], "pnp-9": ["procedure"],
        "wf-v4.0-8": ["procedure"],
    },
    "event": {
        "kds-15": ["事件"], "info-ku-8": ["event"], "pnp-9": ["event"], "wf-v4.0-8": ["event"],
    },
    "research_topic": {
        "kds-15": [], "info-ku-8": ["term_or_concept 需另判"], "pnp-9": ["term 需另判"],
        "wf-v4.0-8": ["structure node: topic"],
    },
    "project_or_program": {
        "kds-15": ["事件", "工序"], "info-ku-8": ["event", "procedure"], "pnp-9": ["event", "procedure"],
        "wf-v4.0-8": ["event", "procedure"],
    },
    "material": {
        "kds-15": [], "info-ku-8": [], "pnp-9": [], "wf-v4.0-8": [],
    },
    "discipline": {
        "kds-15": ["术语", "观念"], "info-ku-8": ["term"], "pnp-9": ["term"],
        "wf-v4.0-8": ["term or structure node; not equivalent"],
    },
    "group": {
        "kds-15": ["家族 (仅亲缘群体)", "机构", "文化"], "info-ku-8": ["institution"],
        "pnp-9": ["family", "institution"], "wf-v4.0-8": ["institution"],
    },
}

CANDIDATES = [
    ("DH-MD-01", "刘既漂", "person", ["B02", "B15"]),
    ("DH-MD-01", "中国馆大门设计", "building", ["B02"]),
    ("DH-MD-01", "美术建筑", "term_or_concept", ["B01"]),
    ("DH-MD-01", "调和中西", "term_or_concept", ["B01"]),
    ("DH-MD-01", "新文化运动", "culture_or_movement", ["B01", "B18"]),
    ("DH-MD-01", "巴黎博览会", "event", ["B18"]),
    ("DH-MD-01", "巴黎博览会", "event", ["B18"]),
    ("DH-MD-02", "Design Issues", "publication", ["B10", "B17"]),
    ("DH-MD-02", "IDEO", "institution", ["B04"]),
    ("DH-MD-02", "Tim Brown", "person", ["B15"]),
    ("DH-MD-02", "设计思维", "term_or_concept", ["B01", "B10"]),
    ("DH-MD-02", "研究议题", "research_topic", ["B10"]),
    ("DH-MD-03", "蜻蜓眼", "work", ["B03"]),
    ("DH-MD-03", "药玉", "term_or_concept", ["B03", "B17"]),
    ("DH-MD-03", "玻璃工艺", "procedure", ["B03", "B14"]),
    ("DH-MD-03", "云林石谱", "publication", ["B06", "B17"]),
    ("DH-MD-03", "高铅玻璃", "material", ["B03", "B16"]),
    ("DH-MD-03", "瓘玉局", "institution", ["B04"]),
    ("DH-MD-04", "颜水龙", "person", ["B08", "B15"]),
    ("DH-MD-04", "日本商工省工艺指导所", "institution", ["B04"]),
    ("DH-MD-04", "兰屿", "place", ["B08"]),
    ("DH-MD-04", "工艺调查", "procedure", ["B08"]),
    ("DH-MD-04", "民艺运动", "culture_or_movement", ["B01", "B18"]),
    ("DH-MD-05", "褙子", "term_or_concept", ["B03"]),
    ("DH-MD-05", "舆服志", "publication", ["B06", "B17"]),
    ("DH-MD-05", "精神气候", "term_or_concept", ["B01"]),
    ("DH-MD-05", "虢国夫人游春图", "work", ["B17"]),
    ("DH-MD-05", "服饰审美转型", "term_or_concept", ["B09"]),
    ("DH-MD-06", "髹饰录", "publication", ["B06", "B17"]),
    ("DH-MD-06", "匋雅集", "publication", ["B06", "B17"]),
    ("DH-MD-06", "传统工艺美术保护条例", "publication", ["B04", "B06"]),
    ("DH-MD-06", "匋雅会", "institution", ["B04"]),
    ("DH-MD-07", "Nell Beecham", "person", ["B15"]),
    ("DH-MD-07", "design inequality", "term_or_concept", ["B01", "B10"]),
    ("DH-MD-07", "design justice", "term_or_concept", ["B01"]),
    ("DH-MD-07", "Mapping New Approaches to Inequality in Design", "event", ["B07"]),
    ("DH-MD-08", "Family Follows Fiction", "project_or_program", ["B11"]),
    ("DH-MD-08", "Alessi", "institution", ["B04", "B11"]),
    ("DH-MD-08", "Nintendo Wii", "work", ["B11"]),
    ("DH-MD-08", "radical innovation", "term_or_concept", ["B01", "B14"]),
    ("DH-MD-08", "meaning change", "term_or_concept", ["B01", "B11"]),
    ("DH-MD-09", "Soil Trust", "institution", ["B05"]),
    ("DH-MD-09", "Growers Without Borders", "group", ["B05", "B15"]),
    ("DH-MD-09", "SoilFeeders", "project_or_program", ["B05", "B11"]),
    ("DH-MD-09", "Farm Studio", "project_or_program", ["B05", "B11"]),
    ("DH-MD-09", "rural Hong Kong", "place", ["B05"]),
    ("DH-MD-09", "organizational exaptation", "term_or_concept", ["B11", "B14"]),
    ("DH-MD-10", "CIDI", "institution", ["B04", "B12"]),
    ("DH-MD-10", "UNLP", "institution", ["B04"]),
    ("DH-MD-10", "National University of Cuyo", "institution", ["B04"]),
    ("DH-MD-10", "Graphic Design", "discipline", ["B13"]),
    ("DH-MD-10", "Verónica Devalle", "person", ["B15"]),
    ("DH-MD-11", "design fixation", "term_or_concept", ["B14"]),
    ("DH-MD-11", "Badke-Schaub", "person", ["B15"]),
    ("DH-MD-11", "Gomez-Senent", "person", ["B15"]),
    ("DH-MD-11", "Design Studies", "publication", ["B17"]),
    ("DH-MD-11", "external stimuli", "term_or_concept", ["B14"]),
    ("DH-MD-12", "AskNature", "work", ["B12"]),
    ("DH-MD-12", "Biomimicry Taxonomy", "work", ["B12", "B14"]),
    ("DH-MD-12", "Systematic Biologically-Inspired Design", "procedure", ["B14"]),
    ("DH-MD-12", "Design-by-Analogy", "procedure", ["B14"]),
    ("DH-MD-12", "The Biomimicry Institute", "institution", ["B04", "B12"]),
    ("DH-MD-13", "PECE", "work", ["B12"]),
    ("DH-MD-13", "Platform for Experimental Collaborative Ethnography", "work", ["B12"]),
    ("DH-MD-13", "Lindsay Poirier", "person", ["B15"]),
    ("DH-MD-13", "PECE design team", "group", ["B05", "B15"]),
    ("DH-MD-13", "digital infrastructure", "term_or_concept", ["B12"]),
    ("DH-MD-13", "critical technical practice", "term_or_concept", ["B01", "B14"]),
    ("DH-MD-14", "Bruce Archer", "person", ["B15"]),
    ("DH-MD-14", "1968 doctoral thesis", "publication", ["B06", "B17"]),
    ("DH-MD-14", "Royal College of Art", "institution", ["B04"]),
    ("DH-MD-14", "Systematic method for designers", "publication", ["B06", "B14"]),
    ("DH-MD-14", "Design Research Society", "institution", ["B04"]),
    ("DH-MD-15", "Cameron Tonkinwise", "person", ["B15"]),
    ("DH-MD-15", "Pericles", "person", ["B07"]),
    ("DH-MD-15", "The Aesthetic Education of Man", "publication", ["B06", "B17"]),
    ("DH-MD-15", "EcoDesign Foundation", "institution", ["B04"]),
    ("DH-MD-15", "ecological politics", "term_or_concept", ["B01"]),
    ("DH-MD-16", "planned obsolescence", "term_or_concept", ["B16"]),
    ("DH-MD-16", "sustainable service-systems", "term_or_concept", ["B16"]),
    ("DH-MD-16", "Martin Heidegger", "person", ["B15"]),
    ("DH-MD-16", "Eternally Yours", "publication", ["B06", "B17"]),
    ("DH-MD-05", "毛织物", "material", ["B03", "B16"]),
]

BOUNDARIES = [
    ("B01", "术语、观念与文化运动",
     "同一名称可能指可定义的词、需要多术语说明的思想，或由共享实践构成的文化运动。KDS 分设术语、观念、文化；其余三套主要用 term 覆盖部分范围。",
     "来源是在定义一个词、论证一组主张，还是描述一个有共享实践的群体/运动？",
     [("DH-MD-01", "美术建筑"), ("DH-MD-04", "民艺运动"), ("DH-MD-07", "design justice"), ("DH-MD-08", "radical innovation")]),
    ("B02", "地点、建筑与作品",
     "建筑作为可进入的固定实体、某地空间、或被设计的作品，在四套体系中没有一致切分。KDS 单列建筑；PNP 将建筑空间放入 place。",
     "原文陈述对象的空间/地点身份、固定建筑实体，还是可移动/可观看的设计作品？",
     [("DH-MD-01", "中国馆大门设计")]),
    ("B03", "材料、器物、术语与工序",
     "玻璃既可指材料，也可指器物、历史术语或制作过程。四套体系都没有独立 material 类型。",
     "这条陈述指向材料本身、一个可识别器物、一个历史用词，还是可重复的制作步骤？",
     [("DH-MD-03", "蜻蜓眼"), ("DH-MD-03", "药玉"), ("DH-MD-03", "玻璃工艺")]),
    ("B04", "机构与政治主体",
     "政府部门、学校、研究中心等组织名称可能具有公共权力，也可能只是专业/教育机构。KDS 将机构与政治主体分开，PNP 的 institution 合并了机构与政治实体。",
     "该对象是否实际行使立法、征税、司法、外交或行政强制权？",
     [("DH-MD-04", "日本商工省工艺指导所"), ("DH-MD-06", "匋雅会"), ("DH-MD-10", "CIDI"), ("DH-MD-10", "UNLP")]),
    ("B05", "组织、松散群体与文化共同体",
     "社会企业、志愿者群体、设计团队、文化运动的组织边界不同。不能因共同参与项目就一律归为机构。",
     "成员资格是否由正式组织关系决定，还是由亲缘或共享实践形成？",
     [("DH-MD-09", "Soil Trust"), ("DH-MD-09", "Growers Without Borders"), ("DH-MD-13", "PECE design team")]),
    ("B06", "出版物与档案",
     "书籍、学位论文、已刊研究与未刊档案在 KDS/INFO/WF 和 PNP 中映射不同；PNP 的 archive 同时承担文献与档案范围。",
     "来源是否已刊行并有书目身份？若未刊，是否以原始文献或档案形态存在？",
     [("DH-MD-03", "云林石谱"), ("DH-MD-06", "髹饰录"), ("DH-MD-14", "1968 doctoral thesis")]),
    ("B07", "一次性事件与长期议题",
     "研讨会、研究项目、政治演讲等可能是事件，也可能是持续项目；人的演讲与演讲文本又可能分别落在人/事件和作品/出版物。",
     "来源描述的是一次发生、可重复活动、一个持续项目，还是该活动留下的文本？",
     [("DH-MD-07", "Mapping New Approaches to Inequality in Design"), ("DH-MD-15", "Pericles")]),
    ("B08", "调查作为事件还是工序",
     "一次实地调查有具体时间与参与者，可作为事件；调查方法若包含可重复角色和步骤，则可能是工序/规程。",
     "这条陈述关注 1930 年代的一次调查经历，还是可重复使用的调查流程？",
     [("DH-MD-04", "工艺调查")]),
    ("B09", "历史时期与事件",
     "气候时期、朝代或审美转型是长时段过程，不自动符合一次性事件的判定。",
     "来源是否提供了有起止时间和参与者的一次发生，还是较长时期的变化/背景？",
     [("DH-MD-05", "第三小冰期"), ("DH-MD-05", "服饰审美转型")]),
    ("B10", "研究议题与知识元",
     "论文中归纳的研究主题可能是研究者可讨论的概念，也可能是组织多个知识元的结构 topic。workflow 明确将 topic 作为 structure node。",
     "该项本身是否有独立事实陈述，还是用于归组多篇文献/多个对象的研究问题？",
     [("DH-MD-02", "研究议题"), ("DH-MD-07", "design inequality")]),
    ("B11", "项目、产品与机构",
     "命名项目可能是持续活动、组织安排、产品系列或作品，不能只按名称或“project”一词确定类型。",
     "该名称指实际组织、限定时间的项目，还是项目中产生的设计作品？",
     [("DH-MD-08", "Family Follows Fiction"), ("DH-MD-08", "Nintendo Wii"), ("DH-MD-09", "SoilFeeders")]),
    ("B12", "数字平台、软件作品与机构",
     "AskNature、PECE 是数字平台。平台可作为可识别的软件/设计作品，也可能被讨论为基础设施概念；承载平台的组织另成机构。",
     "原文指平台软件本身、提供/维护平台的组织，还是平台所代表的基础设施概念？",
     [("DH-MD-12", "AskNature"), ("DH-MD-13", "PECE")]),
    ("B13", "学科与术语、观念或结构层",
     "学科名称可能作为可检索术语、作为一套理论观念，或作为高层研究结构。现有体系没有统一的 discipline 类型。",
     "原文是在命名学科、陈述学科观念，还是把学科作为组织其他材料的研究层级？",
     [("DH-MD-10", "Graphic Design")]),
    ("B14", "概念与可重复方法",
     "设计 fixation、仿生设计等词既可作为理论名称，也可能指含角色和步骤的研究/设计方法。",
     "这段原文是否给出可重复步骤和执行角色？如有，优先检视 procedure；否则检视 term/concept。",
     [("DH-MD-11", "design fixation"), ("DH-MD-12", "Systematic Biologically-Inspired Design"), ("DH-MD-12", "Design-by-Analogy")]),
    ("B15", "人物、群体与关系层",
     "论文会同时出现个人作者、设计团队、创作者、委托者与组织成员。个人/集体身份归对象层，创作、委托、成员关系应留在关系层。",
     "原文断言的是对象自身属性，还是某人与作品/组织之间的联系？",
     [("DH-MD-01", "刘既漂"), ("DH-MD-09", "Soil Trust"), ("DH-MD-13", "Lindsay Poirier"), ("DH-MD-14", "Bruce Archer")]),
    ("B16", "材料属性与类型缺口",
     "材料常是作品属性，也可能作为术语或工艺主题；四套现有规则均未给出专门 material 类型。",
     "材料是否只是对象的材质属性？如材料本身反复成为独立研究对象，再进入字段/类型缺口池审查。",
     [("DH-MD-03", "高铅玻璃"), ("DH-MD-05", "毛织物")]),
    ("B17", "作品、出版物与档案",
     "具体艺术作品、书籍/期刊以及未刊档案可能都以标题或书名号出现；标题形态本身不足以判类型。",
     "原文指可观看/触摸的作品、具书目身份的已刊文本，还是未刊文献/档案材料？",
     [("DH-MD-03", "云林石谱"), ("DH-MD-05", "虢国夫人游春图"), ("DH-MD-14", "Systematic method for designers")]),
    ("B18", "文化运动与一次性事件",
     "运动名称可能表示共享实践/文化形态，也可能在叙事中充当某次历史事件或阶段的简称。",
     "来源把它作为持续共享实践来论述，还是指向有时间边界的具体发生？",
     [("DH-MD-01", "新文化运动"), ("DH-MD-01", "巴黎博览会"), ("DH-MD-04", "民艺运动")]),
]


def source_ref(source_id, phrase, source_map, occurrence=1):
    source = source_map[source_id]
    path = DESKTOP / source["source_path"]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != source["sha256"]:
        raise ValueError(f"Source hash changed: {source['source_path']}")
    lines = raw.decode("utf-8-sig").splitlines()
    folded = phrase.casefold()
    matches = []
    in_references = False
    reference_headings = ("references", "bibliography", "works cited", "参考文献", "注释", "endnotes")
    for line_no, line in enumerate(lines, 1):
        if line.lstrip().startswith("#"):
            heading = line.lstrip("#").strip().casefold()
            in_references = any(item in heading for item in reference_headings)
        start = line.casefold().find(folded)
        if start >= 0:
            matches.append((line_no, line, start, start + len(phrase), in_references))
            continue
        compact_chars = []
        offsets = []
        for index, char in enumerate(line):
            if char.isspace():
                continue
            for folded_char in char.casefold():
                compact_chars.append(folded_char)
                offsets.append(index)
        compact_line = "".join(compact_chars)
        compact_phrase = "".join(char.casefold() for char in phrase if not char.isspace())
        compact_start = compact_line.find(compact_phrase)
        if compact_start >= 0:
            start = offsets[compact_start]
            end = offsets[compact_start + len(compact_phrase) - 1] + 1
            matches.append((line_no, line, start, end, in_references))
    if len(matches) < occurrence:
        raise ValueError(f"Phrase not found ({len(matches)} hits): {source_id}: {phrase}")
    statement_cues = (
        "是", "为", "提出", "影响", "设计", "创作", "担任", "建立", "成立",
        "形成", "包括", "采用", "发展", "引用", "描述", "体现", "认为",
        " is ", " was ", " are ", " were ", " developed ", " designed ",
        " founded ", " includes ", " argues ", " describes ", " presents ",
        " conducted ", " aims ", " became ", " led ",
    )
    def score(match):
        line_no, line, start, end, in_refs = match
        value = 0
        if not line.lstrip().startswith("#"):
            value += 50
        if not in_refs:
            value += 35
        if len(line) > 80:
            value += 10
        if any(cue.casefold() in line.casefold() for cue in statement_cues):
            value += 15
        metadata_markers = (
            "pre-published version", "author’s final version", "permalink:",
            "issn", "doi:", "corresponding author", "title:", "authors:",
        )
        if any(marker in line.casefold() for marker in metadata_markers):
            value -= 60
        return value
    matches.sort(key=score, reverse=True)
    line_no, line, start, end, in_refs = matches[occurrence - 1]
    left = max(0, start - 75)
    right = min(len(line), end + 110)
    quote = line[left:right].strip()
    return {
        "source_id": source_id,
        "path": source["source_path"],
        "sha256": source["sha256"],
        "line": line_no,
        "quote": quote,
        "matched_literal": line[start:end],
        "evidence_context": "bibliography_or_reference" if in_refs else "body_or_metadata_text",
    }


def type_refs():
    result = {}
    for system_id in SYSTEM_IDS:
        data = json.loads((REGISTRY / f"{system_id}.json").read_text(encoding="utf-8-sig"))
        result[system_id] = data
    return result


def main():
    source_map = {source["source_id"]: source for source in MANIFEST["sources"]}
    registries = type_refs()
    curated = []
    for index, (source_id, literal, family, boundary_ids) in enumerate(CANDIDATES, 1):
        reference = source_ref(source_id, literal, source_map)
        curated.append({
            "candidate_id": f"DH-CU-{index:03d}",
            "source_id": source_id,
            "literal": reference["matched_literal"],
            "candidate_family": family,
            "cross_system_type_hypotheses": TYPE_OPTIONS[family],
            "hypothesis_status": "provisional_unselected",
            "boundary_case_ids": boundary_ids,
            "source_ref": reference,
            "formal_card_built": False,
            "note": "从候选池筛出的待审项目。每项有原文锚点；类型选项是并列假设，不是最终类型判定。",
        })
    boundary_rows = []
    for boundary_id, title, issue, question, examples in BOUNDARIES:
        evidence = [source_ref(source_id, phrase, source_map) for source_id, phrase in examples]
        used_options = Counter()
        normalize = lambda value: "".join(value.casefold().split())
        for source_id, example in examples:
            for candidate_source, candidate_literal, family, case_ids in CANDIDATES:
                if candidate_source == source_id and normalize(candidate_literal) == normalize(example):
                    used_options[family] += 1
        systems = {}
        for family in used_options:
            for system_id, options in TYPE_OPTIONS[family].items():
                systems.setdefault(system_id, set()).update(options)
        system_options = {key: sorted(value) for key, value in systems.items()}
        type_lookup = {}
        for family in used_options:
            for system_id, option_labels in TYPE_OPTIONS[family].items():
                for option in option_labels:
                    if option.startswith("structure node"):
                        node_type = option.partition(":")[2].strip()
                        for node in registries[system_id].get("structure_nodes", []):
                            if node.get("node_type") == node_type:
                                type_lookup.setdefault(system_id, []).append({
                                    "label": option,
                                    "source_refs": node.get("source_refs", []),
                                })
                        continue
                    base_option = option.split(" (", 1)[0].split(" 需", 1)[0].strip()
                    for type_row in registries[system_id].get("types", []):
                        if base_option in (type_row.get("label_zh"), type_row.get("id"), type_row.get("role")):
                            type_lookup.setdefault(system_id, []).append({
                                "label": option,
                                "source_refs": type_row.get("source_refs", []),
                            })
        boundary_rows.append({
            "boundary_id": boundary_id,
            "title": title,
            "observed_issue": issue,
            "discriminating_question": question,
            "cross_system_options": system_options,
            "schema_definition_refs": type_lookup,
            "candidate_examples": [literal for _, literal in examples],
            "evidence_refs": evidence,
            "review_status": "ambiguity_reviewed_no_taxonomy_change",
            "formal_type_decision": None,
        })

    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)
    (OUT / "reviewed-candidates.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in curated), encoding="utf-8")
    (OUT / "boundary-review.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in boundary_rows), encoding="utf-8")

    lines = [
        "# 跨体系候选与边界审查",
        "",
        f"已从 16 篇来源中整理 {len(curated)} 个原文候选锚点，并审查 {len(boundary_rows)} 组类型边界。",
        "候选名称均可回查至原文。跨体系类型仅列为待审查的可能落点，没有确定正式类型或写入知识卡。",
        "",
        "| 文献 | 候选锚点 | 暂定候选范围 | 相关边界 | 原文行 |",
        "|---|---|---|---|---:|",
    ]
    for row in curated:
        family = row["candidate_family"]
        systems = "；".join(
            f"{key}: {'/'.join(value)}"
            for key, value in row["cross_system_type_hypotheses"].items()
        )
        lines.append(
            f"| {row['source_id']} | {row['literal']} | {family}；{systems} | "
            f"{', '.join(row['boundary_case_ids'])} | {row['source_ref']['line']} |"
        )
    lines.extend(["", "## 边界复核", ""])
    for row in boundary_rows:
        lines.extend([
            f"### {row['boundary_id']} · {row['title']}",
            "",
            row["observed_issue"],
            "",
            f"判定问题：{row['discriminating_question']}",
            "",
            "候选例证：" + "、".join(
                f"{ref['source_id']} L{ref['line']}「{ref['matched_literal']}」"
                for ref in row["evidence_refs"]
            ),
            "",
            "跨体系现有落点：" + "；".join(
                f"{system_id}：{'/'.join(options) if options else '无直接类型'}"
                for system_id, options in row["cross_system_options"].items()
            ),
            "",
        ])
    lines.extend([
        "## 复核结论",
        "",
        "本轮扩充的是有原文锚点的候选和待裁决问题。未增加类型、字段或谓词。材料、学科、研究议题、数字平台等目前没有跨四套体系一致的直接落点；后续应先按每段的实际陈述判断其是对象、对象属性、关系，还是用于组织材料的结构节点。",
        "",
    ])
    (OUT / "boundary-review.md").write_text("\n".join(lines), encoding="utf-8")
    stats_path = OUT / "stats.json"
    stats = json.loads(stats_path.read_text(encoding="utf-8-sig"))
    stats["curated_candidates"] = len(curated)
    stats["boundary_cases"] = len(boundary_rows)
    stats["formal_cards_written"] = 0
    stats["active_system_id"] = None
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path = REPORT / "README.md"
    report_text = report_path.read_text(encoding="utf-8")
    report_text = report_text.replace(
        "surface-mentions.jsonl 是高召回字面池",
        f"另由人工语义复核整理 {len(curated)} 个跨体系候选和 {len(boundary_rows)} 组边界案例，见 03-knowledge/candidates/design-history-16/reviewed-candidates.jsonl 与 boundary-review.md。surface-mentions.jsonl 是高召回字面池",
    )
    report_path.write_text(report_text, encoding="utf-8")
    print(json.dumps({
        "reviewed_candidates": len(curated),
        "boundary_cases": len(boundary_rows),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()

