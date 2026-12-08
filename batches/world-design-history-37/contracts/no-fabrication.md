# 不编造规则（全部摘自知识库真实文档，非新造规则）

> 本文件是 `my-agent` 的硬约束来源。每条都给出**原文 + 文件 + 行号**，可逐字回查。
> 行号依据本次磁盘文件；来源若变更，先重跑 `adapt_types.py`，再复核本文件。

## 1. 字段与值

| # | 原文 | 出处 |
|---|---|---|
| 1 | 3. **有内容才写**——无支撑的字段整段不出现，不写「待补」「None」。 | `知识蒸馏系统搭建手册(1).md` L340 |
| 2 | 4. **每个值可追溯**——句末带来源与定位，不能只写书名。 | 同上 L341 |
| 3 | **禁止**：只有年份补成 1 月 1 日；估值写成精确值；为填字段编造数值。 | 同上 L367 |
| 4 | 3. **条件字段及历史扩展字段的去向**：有信息则写；未查清则说明；不适用则说明为什么，不能编造值来凑完整。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L45 |
| 5 | 未知、未查、资料未载、不适用与待补要求分清；不以空表或大批“暂无”制造完整性。 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L132 |
| 6 | 可选字段只在有真实内容时写入；不得用空占位制造“完整”。 | `COPYS(1)/.../knowledge-unit-field-contract.md` L29 |
| 7 | 这是结构占位稿，尖括号内容必须换成真实资料，不能直接作为一张成稿登记。 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L67 |

**在 my-agent 的落点**：`adapt_types.py` 只抽来源写出的字段名；示例 YAML 的 `<值>` 一律丢弃
（`value_ignored: true`）；`validate_types.py` 见到 `<...>` / `TODO` / `待补` / `None` 即判 FAIL。

## 2. 来源与定位

| # | 原文 | 出处 |
|---|---|---|
| 8 | `sources[].evidence_ref.doc_id`：真实来源目录标识；没有摄入目录的外部页面不编造 doc_id。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L150 |
| 9 | 精确原文尚未定位时记录 `needs_precise_source_file` 等实际状态；不填写假路径。 | 同上 L155 |
| 10 | `sources[].original_quotes[].text`：不把句意摘要反译为引文，不把 OCR 冒称扫描页逐字校勘。 | `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L35 |
| 11 | 外部网页按实际 URL、访问日期、记录／版本定位，不伪填下列本地路径。 | 同上 L36 |
| 12 | `sources[].evidence_ref.source_file`：实际来源文件路径；不得填不存在的假路径。 | 同上 L38 |
| 13 | 无法精确定位时不写伪路径，使用 `source_file_status: needs_precise_source_file` 并记录原因。 | `COPYS(1)/.../knowledge-unit-field-contract.md` L87 |
| 14 | `name_en` 优先取自原始来源或可审查权威来源；不得只根据 slug 静默推断。 | 同上 L92 |
| 15 | 把摘要加引号当原文 → 引文必须逐字，否则写转述。 | `知识蒸馏系统搭建手册(1).md` L868 |

**在 my-agent 的落点**：`source-registry.json` 只登记真实存在的文件，缺失即终止；
每条产出带 `path + 行号 + quote`，`validate_types.py` 逐条回磁盘复现并核对 sha256。

## 3. 关系、端点与状态

| # | 原文 | 出处 |
|---|---|---|
| 16 | 不得为连关系而造知识元。 | `知识蒸馏系统搭建手册(1).md` L714 |
| 17 | 引用存在只证明可定位，不证明关系成立。 | 同上 L798 |
| 18 | `relations[].claim_id`：确有对应 Claim 时的标识；不能虚构来满足格式。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L171 |
| 19 | 无人工工作流下，新建 KU 不得直接写为 `confirmed` 或 `externally_verified`。 | `COPYS(1)/.../knowledge-unit-field-contract.md` L122 |
| 20 | 类型/子类新增：先入 Other 池，攒够同类再涌现；不得为单个案例新增。 | `知识蒸馏系统搭建手册(1).md` L535 |

**在 my-agent 的落点**：第三步关系证据不足保持 `pending`；示例图不新造类型；
第四步按门槛审查候选，不做单案例晋升。

## 4. 图像资产（与「示例图」直接相关）

| # | 原文 | 出处 |
|---|---|---|
| 21 | `image_assets`：真实图像文件／可引用图像链接及版本；没有本地资产时不造路径。 | `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L316 |
| 22 | 作品图像如已存在，`image_assets` 应保留路径、图注、版本与来源，不能因新模板没写而移除。 | 同上 L327 |

**在 my-agent 的落点**：第三步的「示例图」按图示证据资产登记（图号、图注、所示对象、
页/行定位、关联卡），不造图、不造路径、不造独立类型。

## 5. 本步特有的三条

1. **类型不编造**：文档没写出英文 type id 就保持 `null`；不按常识补 `civilization`、`architecture` 等。
2. **体系不合并**：四套规范并列保存，差异只报告；`active-types.json` 未选基线前不建**正式**卡。
   第二步 `selftest` 语料回读不绑定体系、`not_a_formal_card = true`，不构成正式结果。
3. **章节不预提取**：用户说明第三步才交付设计史章节；本轮不打开任何章节 PDF、不写任何
   《世界设计史》具体知识元。第二步 `02-units/corpus/` 里的 18 张卡全部来自磁盘上真实存在的
   `知识元分析/PNP-KU/examples.md`（18 篇完整卡片源稿），是**引擎回归夹具**，不是章节提取结果。
4. **状态不伪造**：第二步候选卡一律 `my_agent_decision = pending`、关系 `pending_agent_review`、
   缺口 `in_pool`；脚本不判准入、不判关系方向、不自动晋升；正式卡库 `02-units/units/` 保持为空。
5. **工作流调整不编造**：规则锚定在运行时从磁盘实时解析行号，找不到即终止，不硬编码、不沿用旧行号；
   参数 `origin` 必须标明是规范绑定、用户本轮指令还是引擎默认；`not_stated_in_source` 的参数保持 `null`，
   不补造批次大小等数值。无真实章节结构时 A 类自动适配记 `NO_INPUT`，不猜测标题层级。
6. **不把建议写成已实施**：B 类提案默认 `applied = 0`；`threshold.met = true` 只表示达到 8.5 的量化门槛
   （如 `P-04` 仅达「再评估」线），必须另写 `met_means` 与 `apply_blockers`；
   `applied` 状态必须有 `approvals.json` 的 AUTHORIZED 记录；`--approve` 只是显式标志，不冒充身份验证。
7. **覆盖台账不预填**：章节 `file_count = 0` 时台账必须 0 行、任务 0 个；
   「美索不达米亚」等用户举例只作粒度说明，不写成已存在的章名或小节名。
8. **第四步不补英文 id、不写 P4 判定问**：`文化 / 建筑 / 观念 / 工序` 在注册表里 `id = null`
   就保持 `null`，真实批次用中文类型名建卡不构成补 id 的依据；相邻类型的单一区分判定问
   必须为 `null`，由 Agent 按 P4 裁决，脚本不代写（手册 L48）。
9. **语料独立性不混算**：`examples.md` 的 selftest 缺口与 `ArtDeco-KU` 真实批次是不同语料、
   不同独立性组；第四步把前者入池留痕但 `counted_toward_threshold = false`，不借它凑 L537 门槛。
10. **不把论文台账或他书目录冒充《世界设计史》章节覆盖**：`ArtDeco-KU` 的 339 个阅读段是论文逐段精读
    （`chapters = 0`）；`ADBook-KU` 是另一本真实书《装饰艺术运动》，其 `ADB03.md` 中文目录可生成
    85 行逐小节**结构**台账，但 `stage = step-1-type-adaptation`、`no_units = true`，
    三类提取列一律「未提取」。《世界设计史》侧在 `book_root = null` / PDF 0 个时保持 `NO_INPUT` / 0 行，
    不生成任何章名、节名或小节名；两本书在台账里分开标注，不混为一谈。
11. **发现与图谱不预造**：56 张卡数值 ≥20 不等于触发增量发现（P7 / L817 纯语义推理）；
    11 条关系全为 `pending` 时图谱 `NOT_READY`。不生成 Topic/Theme/Dimension/Domain 节点、
    不造图谱边、不为布局推断层级归属（手册 L184、L652；副本 `knowledge-graph` L66）。
12. **闭环不自动**：0 裁决、注册表未改动时 `--mode close-loop` 必须 `DENIED`；
    不把「未触发闭环」写成「已完成闭环」。
13. **不靠刷新哈希掩盖来源漂移**：跨步 `sha256` 不匹配必须查根因并修生成器，
    不直接改 `signals.json` / `CHANGE-PROPOSALS.json` 里已记录的哈希值来让校验变绿。
    本条的实际落点：`validate_units.py` 不再把 `generated_at` 写进被第三步锚定的
    `02-units/reports/validation.json`，运行时间只写入人读的 `validation.md`；
    `01-types/reports/validation.json` 本就不含时间戳，二者哈希均稳定可复现。

---

**机械 vs 语义**：以上规则的执行由 Agent 负责语义判断；脚本只校验「有出处、可复现、无占位符、状态诚实」。
`validate_types.py` / `validate_units.py` / `validate_workflow.py` / `validate_boundary.py` 返回 PASS
**不等于**字段值正确、类型划分合理、关系成立、工作流调整合理或知识结构成立。
`validate_workflow.py` 在报告里明确列出四项未校验：提案合理性、关系成立与方向、图示观测语义、
基线选择与 CLI 授权调用者身份（`state-honesty.md` L23、L38；`apply-gates.md` L14）。
`validate_boundary.py` 另列六项未校验：P4 相邻类型判定、候选关系端点与方向、图像引用与原本图版对应、
56 张卡的类型归属与准入、五层结构的研究问题与共现稳定性、用户身份与授权真实性。
