# 知识元类型 · 内容与字段总表（自动生成）

> 每一行都来自真实规范文档；`L` 为源文件行号，可用它回查逐字原文。
> 本表是**类型定义**，不是具体知识元；本步不生成任何一张卡。

## `kds-15` — KDS 手册 · 15 类

来源：《知识蒸馏系统搭建手册(1).md》

### 类型

| type id | 中文名 | 判定/角色 | 出处 |
|---|---|---|---|
| `person` | 人物 | 可指认到单个自然人，且来源有实质陈述 | `知识蒸馏系统搭建手册(1).md` L217 |
| `family` | 家族 | 成员资格由血缘／婚姻／收养决定 | `知识蒸馏系统搭建手册(1).md` L218 |
| `institution` | 机构 | 成员资格由章程／职务／加入程序决定，不行使公共权力 | `知识蒸馏系统搭建手册(1).md` L219 |
| `—` | 政治主体 | 可立法／征税／司法／外交／行政强制 | `知识蒸馏系统搭建手册(1).md` L220 |
| `—` | 文明 | 已进入国家阶段的最大社会文化单位 | `知识蒸馏系统搭建手册(1).md` L221 |
| `—` | 文化 | 弥散共享的实践／形态／传统／运动，无固定组织边界 | `知识蒸馏系统搭建手册(1).md` L222 |
| `place` | 地点 | 可说「在……之内」 | `知识蒸馏系统搭建手册(1).md` L223 |
| `—` | 建筑 | 被建造、不可移动、可进入 | `知识蒸馏系统搭建手册(1).md` L224 |
| `work` | 作品 | 被制作、可移动、可观看／触摸 | `知识蒸馏系统搭建手册(1).md` L225 |
| `publication` | 出版物 | 经刊行、具书目身份 | `知识蒸馏系统搭建手册(1).md` L226 |
| `—` | 档案 | 未刊、文献形态 | `知识蒸馏系统搭建手册(1).md` L227 |
| `term` | 术语 | 可下定义，指向一个具体词 | `知识蒸馏系统搭建手册(1).md` L228 |
| `—` | 观念 | 需一个以上术语才能说清的思想整体 | `知识蒸馏系统搭建手册(1).md` L229 |
| `event` | 事件 | 一次性、有起止时间与参与者 | `知识蒸馏系统搭建手册(1).md` L230 |
| `—` | 工序 | 可重复、有角色与步骤 | `知识蒸馏系统搭建手册(1).md` L231 |

### 公共字段（元数据层）

| 字段 | requirement | 含义 | 出处 |
|---|---|---|---|
| `title` | required | `中文名（English name）` | `知识蒸馏系统搭建手册(1).md` L309 |
| `name_en` | required |  | `知识蒸馏系统搭建手册(1).md` L310 |
| `type` | required | 15 类之一 | `知识蒸馏系统搭建手册(1).md` L311 |
| `sources` | required | 每条含 `citation`、`location`、`doc_id` | `知识蒸馏系统搭建手册(1).md` L312 |
| `created` | required |  | `知识蒸馏系统搭建手册(1).md` L313 |
| `updated` | required | 每次实质更新一行：日期 + 摘要 | `知识蒸馏系统搭建手册(1).md` L314 |
| `aliases` | optional | 显示名之外的一切名称形式 | `知识蒸馏系统搭建手册(1).md` L315 |
| `sub_type` | optional | 受控子类 | `知识蒸馏系统搭建手册(1).md` L316 |
| `status` | optional | `active / superseded` | `知识蒸馏系统搭建手册(1).md` L317 |
| `conflicts` | optional | 异文与各自依据 | `知识蒸馏系统搭建手册(1).md` L318 |
| `evidence_status` | derived | 不手填 | `知识蒸馏系统搭建手册(1).md` L319 |
| `confidence` | derived | 不手填 | `知识蒸馏系统搭建手册(1).md` L320 |
| `links` | optional | Wikidata／Wikipedia／权威库 | `知识蒸馏系统搭建手册(1).md` L321 |
| `location` | optional | 粗粒度所在地 | `知识蒸馏系统搭建手册(1).md` L322 |

### 正文节结构

| 节 | 出处 |
|---|---|
| 描述           中英双语，语义对应 | `知识蒸馏系统搭建手册(1).md` L329 |
| 知识主体       单值用散文，多条目用表格 | `知识蒸馏系统搭建手册(1).md` L330 |
| 来源语境       本来源的语境、条件、例外 | `知识蒸馏系统搭建手册(1).md` L331 |
| 评价与争议     可选，无则整节省略 | `知识蒸馏系统搭建手册(1).md` L332 |
| 关系           按宾语类型分组，链接到对方卡 | `知识蒸馏系统搭建手册(1).md` L333 |

## `info-ku-8` — INFO-KU · 8 类完整写作示范

来源：《知识元内容与字段详细说明.md》

### 类型

| type id | 中文名 | 判定/角色 | 出处 |
|---|---|---|---|
| `person` | 人物 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L215 |
| `institution` | 机构 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L245 |
| `place` | 地点 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L273 |
| `work` | 作品 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L298 |
| `publication` | 出版物 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L329 |
| `term` | 术语 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L364 |
| `procedure` | 规程 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L394 |
| `event` | 事件 | — | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L422 |

### 公共字段（元数据层）

| 字段 | requirement | 含义 | 出处 |
|---|---|---|---|
| `title` | required | 中文主标题及必要原文；有同名对象时保留消歧信息。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L77 |
| `name_en` | required | 有依据的英文名；描述性翻译应注明，不从文件名猜。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L78 |
| `type` | required | `person / institution / place / work / publication / term / procedure / event` 之一。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L79 |
| `sources` | required | 本条实际绑定的来源列表；每条有可引用的身份和定位。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L80 |
| `created` | required | 该记录创建日期；修订生产文件时不得重置原日期。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L81 |
| `updated` | required | 此记录最近实质修订日期。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L82 |
| `confidence` | required | 当前判断把握：`low / medium / high`；不能由长度或来源数量自动生成。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L83 |
| `consensus` | required | 当前接收状态：`tentative / confirmed / disputed`；不能把模型写完当作人工确认。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L84 |
| `source_count` | required | 去重后来源绑定记录数，须与 `sources` 一致；不是独立证据来源数量。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L85 |
| `last_verified` | required | 最近一次实际核对日期；正文必须说明该次核对的范围。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L86 |
| `review_due` | required | 计划复核日期，不表示到期前一切内容都正确。示范暂以一年为间隔，不制定全库统一周期。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L87 |
| `version` | required | 记录版本；本包是独立示范稿，故从 1 起，不改变底本版本。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L88 |
| `sub_type` | conditional | 类型内部细分；必须符合对象本身，如数学家归 scholar、图书馆归 library。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L94 |
| `tags` | conditional | 主题、时期等检索标签；标签共现不是正式关系。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L95 |
| `disambiguation` | conditional | 同名、同题或不同版本间的身份区别。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L96 |
| `doc_id` | conditional | 历史来源入口标识；多来源对象以 `sources` 逐项绑定为准，不能误挂别的书。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L97 |
| `name_original` | conditional | 原语言名称；与英文转写、中文名区分。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L98 |
| `language_original` | conditional | 原名语言，通常用语言代码。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L99 |
| `script_original` | conditional | 原文书写系统，如 Cyrl；有必要时使用。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L100 |
| `name_latinized` | conditional | 拉丁字母转写，注明采用的拼写。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L101 |
| `name_ascii` | conditional | 确有检索／系统需要时的 ASCII 变体。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L102 |
| `name_zh` | conditional | 中文规范名；历史上已确认的译名状态不能随意降级。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L103 |
| `aliases` | conditional | 可用于检索的真实异名／译名；相邻概念和范围不同的名称不能无条件合并。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L104 |
| `authority_sources` | conditional | 姓名或身份规范控制来源；提供来源和标识，不只写“权威”。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L105 |
| `translation_status` | conditional | 译名状态；如 confirmed、provisional、disputed、machine_suggested。确认须有可追溯依据。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L106 |
| `translation_note` | conditional | 转写、译名选择或异名处理的具体依据。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L107 |
| `evidence_status` | conditional | `unverified / source_backed / partially_verified / externally_verified / model_supported`。针对证据状况，不等于出版许可。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L108 |
| `verification_level` | conditional | L1–L7 的验证入口标签。`consensus != tentative` 时必有；它不是事实正确率评分。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L109 |
| `verification_methods` | conditional | 实际用过的方法，及其范围；网页阅读、书中核对、馆藏核对不能混写成同一种工作。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L110 |
| `primary_domain` | conditional | 主要研究领域。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L111 |
| `secondary_domains` | conditional | 其他有实质关联的研究领域。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L112 |
| `primary_dimension` | conditional | 主分析维度。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L113 |
| `secondary_dimensions` | conditional | 其他分析维度。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L114 |
| `primary_theme` | conditional | 稳定主题代码，如 B.2；与 Topic 研究问题区分。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L115 |
| `secondary_themes` | conditional | 其他稳定主题。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L116 |
| `role_in_theme` | conditional | 在主题中承担的材料角色。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L117 |
| `topic_memberships` | conditional | 多对多研究议题归属，每项说明为什么属于该问题。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L118 |
| `hierarchy_scope_note` | conditional | 对象如何支撑层级研究问题；填写研究内容，不写批次操作流水账。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L119 |
| `relations` | conditional | 已逐项判断类型、方向、端点和证据的关系断言。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L120 |
| `weak_associations` | conditional | 仍有研究价值、尚未达到正式关系要求的联系。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L121 |
| `related` | conditional | 历史导航兼容字段，不可当成正式关系事实源。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L122 |
| `conflicts` | conditional | 历史兼容字段；现行争议详记工作包，并保留可追溯入口。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L123 |
| `name_original_language` | conditional | 与 `language_original` 对照，迁移后保持语言值。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L131 |
| `name_confidence` | conditional | 名称判断把握及原确认依据；与整条内容置信度不同。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L132 |
| `title_translation_status` | conditional | 作品／出版物题名的译名状态、把握和依据，和人名确认分别保留。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L133 |
| `term_original` | conditional | 术语原文和语言；可留作术语专有内容，与公共名称保持一致。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L134 |
| `term_zh` | conditional | 首选译名及有依据的变体。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L135 |
| `academic_translation_status` | conditional | 学术译名状态，不能用新名称字段覆盖掉原确认信息。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L136 |
| `avoid_translations` | conditional | 应避免的误译及选择理由；对概念消歧有实质作用。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L137 |

### 类型专有内容字段

- **`event`**（17 条）：`event_original`、`date_range`、`location`、`participants`、`participant_roles`、`cause`、`process`、`key_dates`、`inputs`、`associated_works`、`associated_publications`、`outputs`、`result`、`outcome_boundary`、`source_basis`、`causation_boundary`、`academic_significance`
    - `event_original`：原事件名称或明确注明的描述性命名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L428
    - `date_range`：事件起止、重要阶段及日期精度，不能随意扩展终点。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L429
    - `location`：对象所在或事件发生地点；分清机构、地址、建筑及历史地名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L430
    - `participants`：参与人、组织、团队与其角色。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L431
    - `participant_roles`：各方做了什么，避免将所有结果归给单一人物。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L432
    - `cause`：来源支持的起因与背景；解释不自动等于因果识别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L433
    - `process`：按时间或阶段展开实际发生的过程。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L434
    - `key_dates`：关键节点及对应发生项。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L435
    - `inputs`：执行方法所需材料、信息或前提。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L436
    - `associated_works`：有来源的具体作品联系，说明馆藏、参与、表现或使用等关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L437
    - `associated_publications`：与事件相关的报告、图书或文献及其角色。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L438
    - `outputs`：方法产出的实体、数据、图形或其他结果。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L439
    - `result`：已知结果和来源评价，区分即时结果与后续影响。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L440
    - `outcome_boundary`：本事件结果与其他地区、时期、行动的区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L441
    - `source_basis`：支撑时间、参与、过程、结果的不同证据。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L442
    - `causation_boundary`：时间先后、叙事解释与因果效应之间的证据区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L443
    - `academic_significance`：对具体研究问题的价值，写出原因和证据归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L444
- **`institution`**（19 条）：`official_name`、`name_zh`、`institution_type`、`parent_institution`、`location`、`active_period`、`founding_year`、`functions`、`collections`、`representative_holdings`、`catalogue_identifiers`、`publishing_roles`、`access_conditions`、`digital_access`、`associated_persons`、`associated_works`、`preservation_role`、`geographic_boundary`、`academic_significance`
    - `official_name`：机构正式名称及其语言，不凭中文简称创造新机构。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L251
    - `name_zh`：中文名及真实译名变体，与名称确认记录相对应。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L252
    - `institution_type`：实际组织性质，如大学图书馆；不是根据馆藏对象推断类别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L253
    - `parent_institution`：上级／隶属机构，有来源时记录组织关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L254
    - `location`：对象所在或事件发生地点；分清机构、地址、建筑及历史地名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L255
    - `active_period`：机构存续、开放或活动时期，说明日期的具体含义。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L256
    - `founding_year`：成立年或已知开放年，不能在两者之间无说明替换。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L257
    - `functions`：实际职责和服务，不只列“重要机构”。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L258
    - `collections`：馆藏或收藏领域；全藏与个例分开。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L259
    - `representative_holdings`：具体馆藏对象及版本、年代、馆藏号。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L260
    - `catalogue_identifiers`：可定位具体实物或记录的馆藏号。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L261
    - `publishing_roles`：机构出版的刊物或出版职责，与所藏出版物不同。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L262
    - `access_conditions`：阅读、预约、申请等访问条件，标注核对日期。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L263
    - `digital_access`：数字资源与访问方式，不以局部数字化推断全部可用。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L264
    - `associated_persons`：相关人物及关系理由；馆藏作者不自动成为机构成员。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L265
    - `associated_works`：有来源的具体作品联系，说明馆藏、参与、表现或使用等关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L266
    - `preservation_role`：保存、编目、修复、传播等具体作用。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L267
    - `geographic_boundary`：机构身份与空间地址的区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L268
    - `academic_significance`：对具体研究问题的价值，写出原因和证据归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L269
- **`person`**（21 条）：`name_original`、`aliases`、`birth_death`、`birthplace`、`deathplace`、`nationality`、`occupation`、`period`、`domain`、`education`、`associated_institutions`、`contribution_scope`、`major_contributions`、`representative_works`、`key_publications`、`education_and_associations`、`awards`、`influenced_by`、`influences`、`family`、`research_boundary`
    - `name_original`：原文全名及对应语言变体；公共元数据与正文不得互相矛盾。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L221
    - `aliases`：已有依据的同一对象异名，不把不同对象混成别名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L222
    - `birth_death`：生卒日期及历法／精度，缺一端时保留已知部分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L223
    - `birthplace`：出生地，分开历史行政归属与今地名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L224
    - `deathplace`：去世地点及历史／现代定位。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L225
    - `nationality`：国籍、政治归属、文化背景分别说明，避免用现代国家直接替换历史身份。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L226
    - `occupation`：有依据的职业、职务与研究身份。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L227
    - `period`：所处历史时期；不能替代精确生卒或任职年表。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L228
    - `domain`：专业或应用领域；与库的层级 domain 编码区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L229
    - `education`：求学、毕业、学位及对应年代，不把硕士与博士混写。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L230
    - `associated_institutions`：就学、任职等关联机构，说明具体关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L231
    - `contribution_scope`：本人的贡献范围及与后世应用的区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L232
    - `major_contributions`：分项写研究、创作或实践贡献，并绑定来源。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L233
    - `representative_works`：代表性作品／研究成果及其身份；有条目时提供链接。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L234
    - `key_publications`：著作和论文的书目、年份、标识；书目核对不等于全文核读。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L235
    - `education_and_associations`：师承、受教、合作与学术影响；不能默认都是正式博士指导。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L236
    - `awards`：奖项、授予对象、授予机构与年份；不明确的项目不补造。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L237
    - `influenced_by`：受到的影响、研究背景及来源归属；关系强度与证据相称。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L238
    - `influences`：后续影响与接收史，区分直接影响、相似性和后人评价。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L239
    - `family`：与生平有关的家庭信息，保持人物之间的贡献归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L240
    - `research_boundary`：实质性对象边界，例如数学基础与后世可视化作品的区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L241
- **`place`**（16 条）：`modern_name`、`historical_names`、`place_type`、`country`、`coordinates`、`spatial_scope`、`administrative_context`、`subregions`、`historical_context`、`period_active`、`related_events`、`associated_persons`、`associated_works`、`data_context`、`map_boundary`、`academic_significance`
    - `modern_name`：现用地名及范围，不覆盖历史名称。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L279
    - `historical_names`：历史称谓及各自年代／范围；不同区域不能当成完全同义词。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L280
    - `place_type`：城市、区域、遗址等地理对象性质。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L281
    - `country`：适用年代的国家归属；跨国或历史变更应说明。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L282
    - `coordinates`：坐标或空间数据定位；区域与线路不强行变成单点。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L283
    - `spatial_scope`：该条采用的地理范围与定义来源。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L284
    - `administrative_context`：行政或统计分类体系及其时期。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L285
    - `subregions`：子区域及划分依据，不将不同体系的分区拼接。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L286
    - `historical_context`：与对象有关的历史环境和使用情境；来源概括与研究分析分清。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L287
    - `period_active`：旧字段：机构可表示存续期；地域应说明它是否仅指研究重点时期。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L288
    - `related_events`：具体相关事件与联系理由，不因同地发生就自动建立强关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L289
    - `associated_persons`：相关人物及关系理由；馆藏作者不自动成为机构成员。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L290
    - `associated_works`：有来源的具体作品联系，说明馆藏、参与、表现或使用等关系。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L291
    - `data_context`：地理对象在具体数据、普查或图形中的统计口径。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L292
    - `map_boundary`：历史图示覆盖范围与其他区域定义的差别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L293
    - `academic_significance`：对具体研究问题的价值，写出原因和证据归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L294
- **`procedure`**（19 条）：`action_name`、`name_en`、`term_zh`、`period_developed`、`developed_by`、`inputs`、`materials_used`、`process_steps`、`step_attribution`、`outputs`、`operating_mechanism`、`constraints`、`quality_checks`、`roles`、`example_works`、`predecessor_procedures`、`successor_procedures`、`historical_context`、`significance`
    - `action_name`：方法的动作对象及目标，回答要做什么。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L400
    - `name_en`：方法的英文名称，与公共元数据一致。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L401
    - `term_zh`：中文术语及其适用范围，避免过宽译名抹去技术区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L402
    - `period_developed`：发展、成熟、流行的时期，分别判断。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L403
    - `developed_by`：实践者、提出者或发展者，只有证据充分才认定唯一发明者。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L404
    - `inputs`：执行方法所需材料、信息或前提。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L405
    - `materials_used`：材料和工具及其适用年代／实例。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L406
    - `process_steps`：有序步骤，写出动作及结果；不将单件图注直接伪造成通用工艺。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L407
    - `step_attribution`：区分历史作者规定的程序与基于来源整理的方法分解。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L408
    - `outputs`：方法产出的实体、数据、图形或其他结果。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L409
    - `operating_mechanism`：输入经操作如何产生结果；这是 procedure 的核心知识。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L410
    - `constraints`：使用条件、局限与参数范围，不编造统一数值。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L411
    - `quality_checks`：与方法本身相关的检查，如试印效果；不是知识库门禁操作。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L412
    - `roles`：设计、制作、出版等参与角色及分工。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L413
    - `example_works`：方法应用的实例作品；作品与方法相区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L414
    - `predecessor_procedures`：有证据的前身工艺；只有比较依据时明确为邻近方法比较。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L415
    - `successor_procedures`：有证据的后续／替代工艺，保留地区、时期和用途限定。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L416
    - `historical_context`：与对象有关的历史环境和使用情境；来源概括与研究分析分清。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L417
    - `significance`：方法带来的具体能力及历史作用。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L418
- **`publication`**（26 条）：`publication_type`、`title_original`、`author`、`editor`、`publisher`、`publication_place`、`publication_year`、`edition`、`language`、`volume_issue`、`pages`、`doi`、`isbn`、`worldcat`、`archive_url`、`contents`、`core_arguments`、`methodology`、`key_concepts_introduced`、`impact`、`citation_count`、`related_ku`、`chicago_citation`、`apa_citation`、`bibliographic_boundary`、`chapter_contributor`
    - `publication_type`：单书、系列、论文、报告等出版身份。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L335
    - `title_original`：作品／出版物原题名及已知题名变体。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L336
    - `author`：作者或机构责任者，不把主持者一律写成唯一作者。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L337
    - `editor`：编者／主持者的具体职责及证据措辞。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L338
    - `publisher`：出版机构；与编制机关、印刷者分别判断。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L339
    - `publication_place`：出版地，绑定具体版本。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L340
    - `publication_year`：作品出版年份、系列时段及版次差异。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L341
    - `edition`：版次、系列层与单卷层的身份区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L342
    - `language`：出版物语言，不等于知识元撰写语言。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L343
    - `volume_issue`：卷、期、年度等著录信息。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L344
    - `pages`：页码／图版数及其单位；系列不强行给单一页数。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L345
    - `doi`：已确认的数字对象标识，区分原版与后来的数字出版版本。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L346
    - `isbn`：对应书籍版本的 ISBN；历史原版与现代重印分开。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L347
    - `worldcat`：对应 OCLC／WorldCat 书目记录，未查到不生成号码。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L348
    - `archive_url`：具体馆藏／数字档案链接；另说明当前访问与历史著录状态。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L349
    - `contents`：内容结构、章节或所含图版，有实质介绍。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L350
    - `core_arguments`：作者明确提出的论点；图集不必强行虚构一个总论点。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L351
    - `methodology`：研究、编制或图形表达方法；说明是作者自述还是读者分析。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L352
    - `key_concepts_introduced`：来源可证明的概念贡献；相关术语不等于首次提出。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L353
    - `impact`：接收、传播与研究影响，保留具名证言及时间。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L354
    - `citation_count`：指定平台、日期和查询口径下的引用数；可选，不能替代学术判断。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L355
    - `related_ku`：出版物涉及的知识元及关系理由，保留可追踪链接。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L356
    - `chicago_citation`：Chicago 引用串；以实际核对到的出版项为限。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L357
    - `apa_citation`：APA 引用串；不凭格式补造缺少的作者或出版机构。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L358
    - `bibliographic_boundary`：系列、卷册、统计年、版年、馆藏覆盖期的区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L359
    - `chapter_contributor`：二级文献中具体章节作者的贡献，不充当被研究出版物的作者。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L360
- **`term`**（21 条）：`term_original`、`term_original_language`、`term_zh`、`academic_translation_status`、`definition`、`scope_note`、`domain`、`characteristics`、`proposed_by`、`proposed_period`、`broader_terms`、`narrower_terms`、`related_terms`、`distinctions`、`examples`、`applications`、`theoretical_lineage`、`critiques`、`historical_context`、`reading_method`、`source_interpretation`
    - `term_original`：原文术语，不以文件名替代原文考证。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L370
    - `term_original_language`：原文术语语言。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L371
    - `term_zh`：中文术语及其适用范围，避免过宽译名抹去技术区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L372
    - `academic_translation_status`：学术译名的现有状态；与定义的证据状态分开。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L373
    - `definition`：定义和必要特征，不能只用单件例子代替概念。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L374
    - `scope_note`：适用范围、排除项和边界情况。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L375
    - `domain`：专业或应用领域；与库的层级 domain 编码区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L376
    - `characteristics`：常见特征；与定义所必需的条件区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L377
    - `proposed_by`：有证据的提出者；未确定不等于不存在。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L378
    - `proposed_period`：术语形成或使用时期，不能把最早已见例子当成确定发明年。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L379
    - `broader_terms`：上位概念及分类依据。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L380
    - `narrower_terms`：下位概念；分析性细分与正式建档术语区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L381
    - `related_terms`：邻近概念与关联性质。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L382
    - `distinctions`：与容易混淆的概念／对象有何区别。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L383
    - `examples`：有来源的实例；实例特征不全部提升为通用定义。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L384
    - `applications`：使用场景与用途，分清历史使用和可能应用。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L385
    - `theoretical_lineage`：概念历史联系与待证谱系，避免无证据线性继承链。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L386
    - `critiques`：具名批评或明确标为分析的问题，不把所有批评写成定论。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L387
    - `historical_context`：与对象有关的历史环境和使用情境；来源概括与研究分析分清。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L388
    - `reading_method`：实质阅读提示，如先辨单位、边界和图例。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L389
    - `source_interpretation`：来源作者的具体解释及其归属，保留有价值的学术视角。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L390
- **`work`**（22 条）：`title_original`、`aliases`、`creator`、`commissioner`、`date`、`year`、`material_medium`、`dimensions`、`mass`、`format`、`collection`、`current_location`、`image_assets`、`visual_features`、`encoding`、`depicted_subject`、`intended_audience`、`cultural_context`、`design_analysis`、`academic_significance`、`critiques`、`instance_boundary`
    - `title_original`：作品／出版物原题名及已知题名变体。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L304
    - `aliases`：已有依据的同一对象异名，不把不同对象混成别名。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L305
    - `creator`：创作人、设计者、绘制者等按职责分列。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L306
    - `commissioner`：委托、批准、资助等职责，避免与创作者混淆。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L307
    - `date`：日期及事件性质，如创作、完成、发射、发表；多实例分别记录。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L308
    - `year`：年份概要；与 date、publication_year 的具体含义保持一致。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L309
    - `material_medium`：材料与媒介，注明适用实例；对应新版 medium。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L310
    - `dimensions`：尺寸、单位及次序，不把局部尺寸推广到整个系列。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L311
    - `mass`：物质量及单位，适用于可核对的实体。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L312
    - `format`：形制、版式或载体组织方式。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L313
    - `collection`：收藏／保存身份；原件、版本、复制品分开。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L314
    - `current_location`：当前所在或已知保存状态，不能冒充实时追踪数据。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L315
    - `image_assets`：真实图像文件／可引用图像链接及版本；没有本地资产时不造路径。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L316
    - `visual_features`：画面构成、图例、符号与布局等可观察特征。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L317
    - `encoding`：数据或信息如何映射为位置、大小、颜色、形状等。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L318
    - `depicted_subject`：图形直接表现的内容，与用途和倡导目标区分。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L319
    - `intended_audience`：预期读者及来源；预期理解与实测理解不同。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L320
    - `cultural_context`：创作、传播和理解所处的文化条件。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L321
    - `design_analysis`：对构图、编码和阅读机制的分析，写明分析归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L322
    - `academic_significance`：对具体研究问题的价值，写出原因和证据归属。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L323
    - `critiques`：具名批评或明确标为分析的问题，不把所有批评写成定论。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L324
    - `instance_boundary`：单件、系列、版本、复制品之间的边界。  — `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L325

## `pnp-9` — PNP-KU · 九类写作格式

来源：《knowledge-unit-writing-guide.md》

### 类型

| type id | 中文名 | 判定/角色 | 出处 |
|---|---|---|---|
| `person` | 人物 | 具体人物；亲缘、师承、职务和称号分别表达 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L160 |
| `family` | 家族 | 有据家族／支系；不以同姓或受雇推定成员 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L161 |
| `institution` | 机构与政治实体 | 组织及政治实体；不同于同名建筑和城市 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L162 |
| `place` | 地点及建筑空间 | 地理与建筑空间；不与政治行动主体或内部作品合并 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L163 |
| `work` | 艺术作品与设计对象 | 独立艺术／设计对象；区分原作、复制、草图、方案及构件 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L164 |
| `archive` | 文献与档案 | 档案及学术文献；区分原件、抄本、版本、刊录及转引 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L165 |
| `term` | 概念与术语 | 概念、词义和用法；不同于具体实例或一次事件 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L166 |
| `procedure` | 程序、机制与惯例 | 一般程序、机制或惯例；不从单一个案制造通则 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L167 |
| `event` | 事件 | 一次具体发生及其阶段；区分计划、尝试、取消与实际发生 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L168 |

### 公共字段（元数据层）

| 字段 | requirement | 含义 | 出处 |
|---|---|---|---|
| `title` | required | `中文名（English name）`。人物有据全名优先；无通行译名时采用忠实暂译并在内容注明；书信可用双语描述性题名 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L25 |
| `name_en` | required | 与 title 中的英文名指向同一对象；英文惯用名与意大利语等原语名分清 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L26 |
| `type` | required | `person` / `family` / `institution` / `place` / `work` / `archive` / `term` / `procedure` / `event` | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L27 |
| `evidence_status` | required | 依真实支持情况填写；整卡状态不代替逐事实的证据范围 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L28 |
| `sources` | required | 登记实际采用的来源；不同非连续页段分别定位，或逐段说明对应关系 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L29 |
| `sources[].citation` | required | 来源书目信息，默认 Chicago 17；详见第8节 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L30 |
| `sources[].location` | required | 书籍明写章节、印刷页、必要的 PDF 页及行段；网页用实际小节／属性／记录位置 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L31 |
| `sources[].sentence_summary` | required | 对支持本卡内容的句意作简短转述；不是逐字引文，也不是整本书的泛泛介绍 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L32 |
| `sources[].original_quotes` | required | 保存实际原书摘录；无原书直接出处的来源不造空引文占位 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L33 |
| `sources[].original_quotes[].source_span` | required | 每条摘录自己的精确定位；不连续位置分条 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L34 |
| `sources[].original_quotes[].text` | required | 保留实际原文和断行；不把句意摘要反译为引文，不把 OCR 冒称扫描页逐字校勘 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L35 |
| `sources[].evidence_ref` | required | 用于本地可追溯来源的原始定位；外部网页按实际 URL、访问日期、记录／版本定位，不伪填下列本地路径 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L36 |
| `sources[].evidence_ref.doc_id` | required | 实际来源标识，须能与来源登记／过程证据对应 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L37 |
| `sources[].evidence_ref.source_file` | required | 实际来源文件路径；不得填不存在的假路径 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L38 |
| `sources[].evidence_ref.source_span` | required | 具体行范围及适用的印刷页、PDF 页；来源版本指纹可引用登记和过程，不在每卡重复全清单 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L39 |
| `created` | required | 对应实际创建日期 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L40 |
| `updated` | required | 对应实际更新日期；不能代替验证日期 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L41 |
| `sub_type` | conditional | 如建筑、书信、文献载体等有实际区分需要时使用；不因此增加第十类知识元 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L47 |
| `tags` | conditional | 按实际内容选用；标签不自动成为知识关系或发现层级 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L48 |
| `process_ref` | conditional | 连接既有阅读、对齐或裁决记录；不复制过程正文进卡 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L49 |
| `confidence` | conditional | 有判断依据才赋值；不默认全库同一值 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L50 |
| `consensus` | conditional | 记录实际共识状态；来源多不自动等于 confirmed | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L51 |
| `verification_level` | conditional | 仅在实际核验后填写；本说明不另解释或重定义各级 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L52 |
| `last_verified` | conditional | 只有实际验证事件发生后才填写 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L53 |
| `review_due` | conditional | 无复查安排不制造日期 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L54 |
| `source_count` | conditional | 如存储，必须与实际来源绑定一致；也可派生 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L55 |
| `version` | conditional | 普通文档不强制填初稿版本；Git 和过程记录追溯修改 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L56 |
| `topic_memberships` | conditional | 仅在相关涌现结构实际形成后使用；目前不为格式完整而填写 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L57 |
| `relations` | conditional | 现有 frontmatter.relations 只作迁移对照，不是新写正式关系的入口 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L58 |
| `weak_associations` | conditional | 不自动转正；共现与正文链接同样不自动成为正式边 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L59 |

### 内容维度分组（中文原文，未拆成机器字段名）

- **`*`**：履历／沿革；历史名称；参与者／成员；所有权变迁；管理／使用／存放；作品清单；评价；研究文献
- **`archive`**：题名；基本信息；责任者；通信对象；成文；版本；出版；保管；刊录与转引；相关研究；1；2
- **`event`**：名称；基本信息；参与者；背景与缘起；经过；结果与后续；相关对象；不同叙述与研究；1；2
- **`family`**：名称；基本信息；起源与支系；成员；联姻；称号与继承；赞助活动；财产与收藏；家族沿革；评价与研究；1；2
- **`institution`**：名称；基本信息；地点；创设与组织；负责人；成员；活动与变更；赞助与收藏；评价与研究；1；2
- **`person`**：姓名；称号与头衔；基本信息；身份；亲缘；家族归属；教育与师承；职业与生平履历；作品；评价与研究；1；2
- **`place`**：名称；基本信息；分期归属；历史角色；空间沿革；相关活动；评价与研究；建筑基本信息；营建参与者；营建沿革；所有权；管理与使用；内部空间与作品；1；2
- **`procedure`**：名称；基本信息；参与角色；步骤；规则与例外；历史变化；实施案例；评价与研究；1；2
- **`term`**：名称；基本信息；释义；历史用法；概念辨析；来源实例；评价与研究；1；2
- **`work`**：题名；基本信息；尺寸；创作者；委托与赞助；创作过程；版本与存世；所有权与流传；保管与存放；评价与研究；1；2

### 正文节结构

| 节 | 出处 |
|---|---|
| 内容 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L95 |
| 关系与证据 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L117 |

## `wf-v4.0-8` — workflow 副本 v4.0 · 8 类

来源：COPYS(1)/knowledge-distillation-workflow 内的领域规则与字段契约

### 类型

| type id | 中文名 | 判定/角色 | 出处 |
|---|---|---|---|
| `person` | — | 自然人行动者 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L17 |
| `institution` | — | 组织实体（博物馆/图书馆/学校/报社/出版社） | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L18 |
| `place` | — | 地理坐标点 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L19 |
| `work` | — | 视觉/物质/设计对象 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L20 |
| `publication` | — | 书目身份文本 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L21 |
| `term` | — | 稳定术语/概念名称/设计原则 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L22 |
| `procedure` | — | 可操作知识/流程/工艺 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L23 |
| `event` | — | 单一历史发生项 | `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L24 |

### 公共字段（元数据层）

| 字段 | requirement | 含义 | 出处 |
|---|---|---|---|
| `title` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L10 |
| `name_en` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L11 |
| `type` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L12 |
| `sources` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L13 |
| `created` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L15 |
| `updated` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L16 |
| `confidence` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L17 |
| `consensus` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L18 |
| `source_count` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L19 |
| `last_verified` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L20 |
| `review_due` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L21 |
| `version` | required |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L22 |
| `sub_type` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L32 |
| `tags` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L33 |
| `disambiguation` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L34 |
| `doc_id` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L35 |
| `name_original` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L37 |
| `language_original` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L38 |
| `script_original` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L39 |
| `name_latinized` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L40 |
| `name_ascii` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L41 |
| `name_zh` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L42 |
| `aliases` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L43 |
| `authority_sources` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L44 |
| `translation_status` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L45 |
| `translation_note` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L46 |
| `evidence_status` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L48 |
| `verification_level` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L49 |
| `verification_methods` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L50 |
| `primary_domain` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L52 |
| `secondary_domains` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L53 |
| `primary_dimension` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L54 |
| `secondary_dimensions` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L55 |
| `primary_theme` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L56 |
| `secondary_themes` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L57 |
| `role_in_theme` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L58 |
| `topic_memberships` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L59 |
| `hierarchy_scope_note` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L60 |
| `relations` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L62 |
| `weak_associations` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L63 |
| `related` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L64 |
| `conflicts` | optional |  | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L65 |

### 类型专有内容字段

- **`event`**（22 条）：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`、`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`、`sub_type`、`name_en`、`date_range`、`location`、`key_participants`、`cause`、`process`、`outcome`
    - `date`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `location`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `participants`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `cause`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `result`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `associated_works`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
    - `source_basis`：`date`、`location`、`participants`、`cause`、`result`、`associated_works`、`source_basis`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L110
- **`institution`**（23 条）：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`、`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`、`publishing_roles`、`sub_type`、`name_en`、`name_original`、`language_original`、`name_zh`、`location`、`period_active`、`associated_persons`、`associated_works`、`associated_publications`
    - `official_name`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
    - `institution_type`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
    - `location`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
    - `active_period`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
    - `parent_institution`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
    - `collections`：`official_name`、`institution_type`、`location`、`active_period`、`parent_institution`、`collections`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L104
- **`person`**（26 条）：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`、`name_original`、`language_original`、`name_zh`、`birth_death`、`occupation`、`nationality`、`contribution_scope`、`representative_works`、`authority_sources`、`sub_type`、`name_en`、`birth_death`、`nationality`、`period`、`domain`、`major_contributions`、`key_works`、`key_publications`、`influences`、`influenced_by`
    - `birth_death`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
    - `nationality`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
    - `occupation`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
    - `contribution_scope`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
    - `representative_works`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
    - `associated_institutions`：`birth_death`、`nationality`、`occupation`、`contribution_scope`、`representative_works`、`associated_institutions`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L103
- **`place`**（19 条）：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`、`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`、`sub_type`、`name_en`、`location_coords`、`period_active`、`associated_persons`、`associated_cases`、`academic_significance`
    - `modern_name`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
    - `historical_names`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
    - `coordinates`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
    - `spatial_scope`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
    - `administrative_context`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
    - `related_events`：`modern_name`、`historical_names`、`coordinates`、`spatial_scope`、`administrative_context`、`related_events`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L105
- **`procedure`**（25 条）：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`、`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`、`sub_type`、`name_en`、`period_developed`、`developed_by`、`materials_used`、`process_steps`、`description`、`tools`、`significance`、`predecessor_procedures`、`successor_procedures`
    - `action_name`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `steps`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `inputs`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `outputs`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `constraints`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `example_works`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
    - `historical_context`：`action_name`、`steps`、`inputs`、`outputs`、`constraints`、`example_works`、`historical_context`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L109
- **`publication`**（37 条）：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`、`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`、`sub_type`、`name_en`、`author`、`year`、`publisher`、`language`、`doi`、`isbn`、`journal`、`volume_issue`、`pages`、`core_arguments`、`methodology`、`key_concepts_introduced`、`impact`、`citation_count`、`related_ku`、`apa_citation`、`chicago_citation`
    - `title_original`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `author`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `publication_year`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `publisher`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `doi`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `isbn`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `worldcat`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `archive_url`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
    - `edition`：`title_original`、`author`、`publication_year`、`publisher`、`doi`、`isbn`、`worldcat`、`archive_url`、`edition`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L107
- **`term`**（25 条）：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`、`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`、`academic_translation_status`、`sub_type`、`name_en`、`term_original`、`term_original_language`、`term_zh`、`academic_translation_status`、`proposed_by`、`definition`、`domain`、`related_terms`
    - `term_original`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `term_zh`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `definition`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `scope_note`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `broader_terms`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `narrower_terms`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
    - `related_terms`：`term_original`、`term_zh`、`definition`、`scope_note`、`broader_terms`、`narrower_terms`、`related_terms`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L108
- **`work`**（25 条）：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`、`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`、`name_en`、`creator`、`date`、`material_medium`、`dimensions`、`current_location`、`cultural_context`、`academic_significance`、`design_analysis`
    - `title_original`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `creator`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `year`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `medium`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `format`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `collection`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `image_assets`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106
    - `visual_features`：`title_original`、`creator`、`year`、`medium`、`format`、`collection`、`image_assets`、`visual_features`  — `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` L106

### 正文节结构

| 节 | 出处 |
|---|---|
| 1. `## 描述` 或 `## 定义` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L9 |
| 2. `## 核心内容` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L10 |
| 3. `## 在层级体系中的位置` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L11 |
| 4. `## 相关知识元` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L12 |
| 5. `## 验证状态` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L13 |
| 6. `## 参考文献` | `COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/body-template.md` L14 |

