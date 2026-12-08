# 逐小节精读规范（第四步·全书同粒度）

适用范围：《世界设计史》第 1—37 章正文。**一章一章读，一个小节一张卡，不抽样、不跳节。**
基准样例：`extracts/ch02.json`（第二章 8 个小节 / 104 知识元 / 33 关系 / 11 图 / 29 疑点，校验 PASS）。
本章基准的作用只有一个：**粒度**。不是让你抄它的内容，是让你达到同样的细度。

## 0. 输入

`workorders/chNN.json` 是本章的阅读工作单，已经按行号切好：

```json
{"chapter":"ch02","label":"6第2章早期文明","source_path":"...","source_sha256":"...",
 "sections":[{"sid":"ch02-s01","title":"美索不达米亚","heading_line":9,"span":[9,71],
   "paragraphs":23,"chars":5432,
   "text":[{"line":10,"text":"..."}, ...],
   "figures":[{"caption_no":"2.01","caption_line":18,"caption_quote":"图 2.01：…","image":"images/…jpg","asset_exists":true}]}]}
```

- `text` 就是该小节正文**逐字**，带真实行号；**只读你分到的这一章**，不要跨章。
- `figures` 是该小节的图，**每一条都要在精读卡里出现一次**（`figures` 数组长度必须相等）。
- 工作单里 `caption_quote` 是逐字图注，精读卡里**原样照抄**，一个字都不许改、不许补标点。
- 三个层级字段只用于理解结构，不改变 sid：
  `level`（2＝大节，标题带 `·`；3＝子节）· `level_kind` · `parent_sid`（挂最近的前一个大节）。
- `text_status`：`ok` 正常 / `thin` 正文不足 200 字 / **`empty` 只有标题、转写里没有正文**。
  标 `empty` 的小节**不许建任何知识元或关系**，必须写一条 `boundary_notes`（kind=`empty_section` 或 `ocr_heading`）说明为什么空。

## 1. 输出

写到 `extracts/chNN.json`：

```json
{"chapter":"ch02","label":"6第2章早期文明","source_path":"<照抄工作单>","source_sha256":"<照抄工作单>",
 "read_mode":"逐小节精读：…",
 "sections":[{"sid":"ch02-s01","title":"美索不达米亚","heading_line":9,"span":[9,71],
   "read":{"paragraphs_read":23,"complete":true},
   "units":[...],"relations":[...],"figures":[...],"boundary_notes":[...]}]}
```

- `sections` 必须与工作单 **sid 一一对应、顺序一致、一个不少**。
- `paragraphs_read` = 工作单 `paragraphs`；`complete` 必须 `true`（读完了才写）。

## 2. 知识元（units）

收「**有名字且有实质陈述**」的对象。一个对象一条：

```json
{"uid":"ch02-s01-u05","name":"彩陶（奥贝德彩陶碗）","type":"作品","type_id":"work",
 "role":"subject","decision":"admit",
 "type_basis":"被制作、可移动、可观看：碗，图 2.01 有图证。",
 "evidence":[{"line":15,"quote":"工匠们创造了彩陶"}]}
```

硬规则：

1. `uid` = `<sid>-uNN`，两位起编号，小节内唯一、连续。
2. `type` 只能取下面 15 个中文标签之一，**逐字**：
   `人物 家族 机构 政治主体 文明 文化 地点 建筑 作品 出版物 档案 术语 观念 事件 工序`
3. `type_id` 必须与类型注册表一致（第一步 `kds-15` 只给了部分英文 id）：
   | type | type_id |
   |---|---|
   | 人物 | `person` |
   | 家族 | `family` |
   | 机构 | `institution` |
   | 政治主体 | `null` |
   | 文明 | `null` |
   | 文化 | `null` |
   | 地点 | `place` |
   | 建筑 | `null` |
   | 作品 | `work` |
   | 出版物 | `publication` |
   | 档案 | `null` |
   | 术语 | `term` |
   | 观念 | `null` |
   | 事件 | `event` |
   | 工序 | `null` |
   **不许自己给 null 的类型编英文 id。**
4. `type_basis` 一句话说明**为什么**是这个类型，要落在手册的准入判定问上（例：地点＝可说「在……之内」；作品＝被制作、可移动、可观看）。
5. `decision`：`admit`（有名字 + 有实质陈述）/ `pending`（类型边界或证据存疑，说明写在 `type_basis`）/ `reject`（只被提到，没陈述）。
6. `evidence` 至少 1 条，**必须**：
   - `line` 落在该小节 `span` 内；
   - `quote` 是工作单 `text` 里该行的**逐字子串**（8—40 字最稳，别跨行、别改写、别补字）。
7. 数量：按篇幅来。第二章每小节 3—19 条。**长小节不要偷懒只写 5 条**；短小节（1—2 段）3—6 条即可。
8. 不收：纯年代数字、纯形容词、只在图注里出现且正文无陈述的器物（图注信息放 `figures`）。

## 3. 知识关系（relations）

只收**原文明确陈述**的关系，不推理、不补全：

```json
{"rid":"ch02-s01-r01","subject_uid":"ch02-s01-u05","predicate":"uses_procedure","object_uid":"ch02-s01-u06",
 "direction_basis":"原文「彩陶需要两道工序」，器物为工序的使用方。",
 "evidence":[{"line":15,"quote":"彩陶需要两道工序"}]}
```

硬规则：

1. `rid` = `<sid>-rNN`；`subject_uid` / `object_uid` 必须是本节已登记的 uid（**不跨小节建边**）。
2. `predicate` 只能取受控表 **67 条正式谓词**（`legacy_generic_types` 里的 `involves_person / relates_to_* / related_to` **不算正式谓词，不许用**）：
   `associated_institution associated_person associated_work author_of authored_by challenged_by challenges_claim cited_by cites commentary_by commentator_on commissioned_by commissioner_of compiled_by compiler_of contains contributed_by contributor_to created_by creator_of derived_from disambiguates exemplified_by has_subject host_of hosted_by illustrated_by illustrator_of includes_unit influenced influenced_by instantiates introduced_by introducer_of located_at location_of member_of merged_into name_authority_for occurred_at operated_by operates operationalized_by operationalizes part_of popularized_by popularizer_of predecessor_of procedure_used_by published_by publisher_of renamed_from replaces same_as scene_of source_of subject_of successor_of supported_by supports_claim text_author_of text_authored_by translation_of uses_procedure variant_of visualized_in visualizes`
3. **没有合适谓词时不要硬塞**：写 `"predicate": null` 并给出 `"predicate_gap_note"`（说明缺哪种关系）。这是第四步最需要的发现。
4. `direction_basis` 必填：一句话说明方向依据（原文主动/被动、时间先后、整体/部分）。**方向不能靠猜**。
5. `evidence` 至少 1 条，规则同 units。
6. 一章里 relations 数量大致是 units 的 25%—40%。全是 null 谓词说明你没找到关系，全是硬塞说明你在编。

## 4. 示例图（figures）

工作单里每条图都要出现一次，长度必须相等：

```json
{"fid":"ch02-s01-f01","caption_no":"2.01","caption_line":18,
 "caption_quote":"<原样照抄工作单 caption_quote>","image":"<原样照抄工作单 image>",
 "shows":"图里能看到什么 + 它支撑正文哪一句。",
 "linked_uids":["ch02-s01-u05"]}
```

- `caption_quote` / `image` / `caption_line` 三个字段**照抄，不许改动**（校验器逐字比对）。
- `shows` 写「画面内容 + 对应正文陈述」，不要写评价。
- `linked_uids` 指向本节相关 uid；对不上就空数组，别硬连。
- 若该节 `figures` 为空，就写 `[]`，并在 `boundary_notes` 里记一条 `figure_gap`。

## 5. 边界疑点（boundary_notes）

第四步的价值全在这里。**真疑点才写，不硬凑**。每条：

```json
{"kind":"type_ambiguity","note":"……为什么模糊、两个读法各是什么、为什么不代判。",
 "evidence":[{"line":26,"quote":"每个城邦都有各自的神庙"}]}
```

`kind` 用这些（可新增，但要在 note 里说清）：
`type_ambiguity`（类型两可）· `type_gap`（15 类里没有对应类型）· `type_boundary`（两个相邻类型的边界）·
`predicate_gap`（谓词缺失）· `field_gap`（字段缺失）· `name_boundary`（同名/别名/指称不清）·
`figure_gap`（有实物无图）· `figure_asset_gap`（引用了图但本地无资产）· `transcription_defect`（转写残缺，如年代缺连接号）·
`layout_inconsistency`（图注与图片顺序反常）· `evidence_boundary`（结论本身是「学者猜测/尚未确定」）·
`claim_boundary`（学界争议）· `collection_boundary`（集合/窖藏无类型）· `section_kind`（专栏/插页与正文小节口径）·
`empty_section`（只有标题、转写无正文）· `ocr_heading`（标题本身是转写乱码/表格串行）

## 6. 交活前自检（必须做）

```bash
cd C:/Users/TJW/Desktop/知识库/my-agent
python -B -X utf8 04-boundary/scripts/validate_close_read.py --chapter chNN -v
```

必须看到 `[PASS]` 且 `小节 N/N`、`证据复现 X/X`。有错就改 JSON 再跑，直到 PASS。
**不要改工作单、不要改脚本、不要改源书**。校验器报「引文无法复现」时，是引文抄错了字，回工作单原文复制。

## 7. 七条不许

1. 不许编原文没有的对象、年代、人名、地名、图注。
2. 不许给 `null` 类型补英文 id。
3. 不许用 legacy 谓词凑数，也不许把 `related_to` 当万能胶。
4. 不许跳小节、跳图、跳段（`paragraphs_read` 要和 `read.complete` 对得上）。
5. 不许把「学者推测」写成确定结论（用 `pending` 或 `evidence_boundary`）。
6. 不许写「待补」「None」「TODO」「…」这类占位。
7. 不许跨章引用、跨小节建边。
