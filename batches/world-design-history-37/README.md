# my-agent · 四步交付说明

**第四步 Art Deco 精读**　[逐篇目录](04-boundary/batches/ArtDeco-精读/目录.md) · [类型边界与发现](04-boundary/batches/ArtDeco-精读/类型边界与发现.md)。

**当前文献批次**　[Art Deco 工作台](03-workflow/实源工作流/工作台.md) · [第三步使用说明](03-workflow/实源工作流/使用说明.md) · [第四步审查说明](04-boundary/README.md)。下文保留了原有引擎的基线回归数据。

**书级批次（三步均已跑通）**　[ADBook-KU《装饰艺术运动》](02-units/batches/ADBook-KU/README.md)：11/15 类适用、首批 29 张卡 / 89 条证据、工作流 10 信号 / 8 提案（0 条自动生效）；三步校验均 PASS。

> 目标：搭建**自己的**知识蒸馏系统。
> 第一步「类型（内容与字段）」、第二步「具体知识元」、第三步「工作流调整」、
> 第四步「类型边界审查与发现」的**引擎**均已完成并校验 PASS。
> 第四步用知识库里真实执行过的 `ArtDeco-KU` 文献批次与 `ADBook-KU` 真实书目录做了实质审查。
> **没有预造任何《世界设计史》的具体知识元**；全局生效基线未选、设计史侧逐小节覆盖台账 0 行。

> **本轮更正的磁盘事实**：会话前期「全库 0 个 PDF、章节目录不存在」只对《世界设计史》章节成立。
> 知识库里其实已有 `02-units/batches/ArtDeco-KU/`（20 篇论文、56 张正式卡）、
> `03-workflow/实源工作流/`（339 个逐段阅读段）与
> `02-units/batches/ADBook-KU/`（另一本真实书《装饰艺术运动》，10 个章节转写文件、真实中文目录）。
> 但它们都**不是《世界设计史》章节精读**：论文批次的 `chapters = 0`，书级批次只做完类型适配、尚未建卡。

## 1. 四步各交付了什么

| 步 | 交付 | 真实产出 | 校验 |
|---|---|---|---|
| 1 | 类型自动适配引擎：8 种抽取器从 4 份真实规范读出类型 + 字段 | 4 套并列注册表、字段总表、差异报告、别名观测 | 742 条目 / 828 条溯源 / 0 错误 `PASS` |
| 2 | 具体知识元适配引擎：来源切分 → 四层结构化卡 → 对齐观察 → 分类账/缺口池 | 18 张**语料回读**候选卡、分类账、缺口池、字段观察报告 | 18 卡 / 6172 条溯源 / 0 错误 `PASS` |
| 3 | 工作流适配引擎：规则锚定 → 基线版本化 → 调整信号 → A 类机械适配 / B 类提案 → 覆盖台账 | 38 锚定、10 信号、8 提案、v0.1 基线快照、0 行覆盖台账 | 107 条引用 / 21 观测值重算 / 0 错误 `PASS` |
| 4 | 边界审查与发现引擎：类型覆盖 / P4 判定问 / 8.5 门槛 / 缺口池 / 发现与图谱就绪 / 逐小节台账 | 42 锚定、15 类 vs 11 类、P4 判定问 11/11 一致、5 组相邻类型对、32 条缺口池、0 晋升、真实目录台账 85 行 | 440 条引用 / 42 锚定 / 0 错误 `PASS` |

**第一步**把知识库里真实存在的四份规范读成机器可用的类型注册表，逐条带原文行号：

| 体系 | 来源 | 类型 | 公共必需字段 | 条件/可选 | 类型专有字段条目 |
|---|---|---:|---:|---:|---:|
| `kds-15` | 知识蒸馏系统搭建手册(1).md | 15 | 14 | 0 | 0（手册只给 5 类字段数，如实记为观测） |
| `info-ku-8` | 知识元内容与字段详细说明.md | 8 | 12 | 37 | 161 |
| `pnp-9` | knowledge-unit-writing-guide.md | 9 | 17 | 13 | 0（用中文「内容分组」描述，存 111 条，不造英文字段名） |
| `wf-v4.0-8` | workflow 副本的 4 份契约 | 8 | 12 | 30 | 202 |

**第二步**用 `知识元分析/PNP-KU/examples.md` 里 18 篇**真实完整卡片源稿**（5908 行）做回归夹具，
验证引擎能把具体对象变成带证据的四层卡：元数据 / 内容 / 关系 / 证据。
每条值都有 `文件路径 + 真实行号 + 逐字原文`，可回磁盘复现。

> 那 18 张卡的对象是哈斯克尔、卡拉瓦乔、阿尔多布兰迪尼家族、罗马、威尼斯等，
> 来自知识库里另一份真实语料，**不是《世界设计史》的知识元**。
> 它们标 `not_a_formal_card = true`，放在 `corpus/`，正式卡库 `units/` 仍为 0 张。

## 2. 怎么跑

```bash
# 第一步
cd "C:/Users/TJW/Desktop/知识库/my-agent/01-types/scripts"
python -X utf8 adapt_types.py --dry-run
python -X utf8 adapt_types.py
python -X utf8 validate_types.py          # 必须 PASS

# 第二步
cd "../../02-units/scripts"
python -X utf8 adapt_units.py             # selftest：真实语料回读
python -X utf8 validate_units.py          # 必须 PASS
python -X utf8 adapt_units.py --mode ingest   # 正式入口；当前返回 NO_INPUT

# 第三步
cd "../../03-workflow/scripts"
python -X utf8 adapt_workflow.py --mode anchors    # 38 个规则锚定是否全部命中
python -X utf8 adapt_workflow.py                   # 全量观察 + 提案 + 台账 + 基线快照
python -X utf8 validate_workflow.py                # 必须 PASS
python -X utf8 adapt_workflow.py --mode apply --proposal P-04 --approve  # 当前必被拒绝

# 第四步
cd "../../04-boundary/scripts"
python -X utf8 adapt_boundary.py --mode anchors    # 42 个规则锚定
python -X utf8 adapt_boundary.py                   # 全量审查（run）
python -X utf8 adapt_boundary.py --mode chapters  # 刷新章→节→小节台账
python -X utf8 validate_boundary.py               # 必须 PASS

# 章节清单（只登记状态，不读内容）
cd "../.."
python -X utf8 sources/scan_chapter_sources.py
```

环境：Python 3.13，**只用标准库**，不需要 PyYAML 等第三方依赖。四步重跑都幂等。

## 3. 主要产出文件

| 文件 | 作用 |
|---|---|
| `01-types/registry/<system_id>.json` | 四套体系各自的类型 + 字段注册表，每条带 `source_refs` |
| `01-types/registry/TYPE-FIELD-TABLE.md` | **人可读总表**：每个类型/字段带 `L行号`，可直接回查原文 |
| `01-types/registry/DIFF-REPORT.md` | 四套体系差异，只呈现不裁决 |
| `01-types/registry/active-types.json` | 生效基线，仍为 `null` |
| `02-units/corpus/UNIT-INDEX.md` | 18 张候选卡索引：真实对象名 + 行区间 + 每层计数 |
| `02-units/corpus/FIELD-OBSERVATIONS.md` | **字段/类型/谓词/示例图对齐观察**（人读） |
| `02-units/corpus/ledger.json` / `gaps.json` | 分类账（全 `pending`）与缺口池（全 `in_pool`，第四步输入） |
| `02-units/reports/ingest-status.json` | 正式建卡入口的空转状态与两个 blocker |
| `02-units/unit-card.schema.json` | 卡的四层结构契约 |
| `03-workflow/versions/workflow-v0.1.json` | **工作流基线快照**：12 节点 / 10 参数 / 5 条用户硬约束 + 38 条已解析 SourceRef |
| `03-workflow/observations/SIGNALS.md` | **10 条调整信号**（人读），每条观测值带文件行号与逐字原文 |
| `03-workflow/proposals/CHANGE-PROPOSALS.md` | **8 条 B 类提案**：状态、8.5 门槛、可授权阻断项、规则依据 |
| `03-workflow/reports/adaptation-log.md` | 工作流调整记录：A 类留痕 + B 类状态，不把建议写成已实施 |
| `03-workflow/chapters/COVERAGE-LEDGER.md` | 章→节→小节覆盖台账（当前 `NO_INPUT`、0 行） |
| `03-workflow/chapters/TASK-QUEUE.md` | 逐小节精读任务单（当前 0 个任务） |
| `03-workflow/workflow.schema.json` | 第三步产出结构契约与 8 条硬规则 |
| `04-boundary/reviews/TYPE-BOUNDARY-REVIEW.md` | **类型边界审查**：15 类 vs 实际 11 类、注册表 `admission_test` ↔ 批次 `type_test` 11/11 逐字一致、5 组相邻类型对待裁决 |
| `04-boundary/reviews/THRESHOLD-AUDIT.md` | **门槛核算**：新类型/字段/谓词 0；「设计」3 条跨 3 来源只到再评估；56 卡 ≥20 但未触发发现 |
| `04-boundary/pools/BOUNDARY-POOLS.md` | 32 条缺口池，进池不删除、可复活，0 晋升 |
| `04-boundary/discovery/DISCOVERY-STATE.md` | 五层发现状态 + 知识图谱 `NOT_READY` |
| `04-boundary/chapters/CHAPTER-COVERAGE.md` | **逐章逐小节台账**：《世界设计史》0 行；`ADBook-KU` 真实目录 85 行（68 个最细小节），三类提取未开始 |
| `04-boundary/reports/validation.md` | 440 条 SourceRef 逐条复现、门槛重算、0 错误 |
| `skills/01-adapt-types/SKILL.md`、`skills/02-adapt-units/SKILL.md`、`skills/03-adapt-workflow/SKILL.md`、`skills/04-boundary-review/SKILL.md` | 四步技能定义 |
| `contracts/four-step-contract.md`、`no-fabrication.md` | 四步接口（含逐章逐小节精读标准）与不编造规则 |

## 4. 第二步从真实语料里读出的三件事

1. **类型覆盖差异被真实卡印证**：`archive` 只在 `pnp-9` 有；`family` 只在 `kds-15`/`pnp-9`；
   `procedure` 在 `kds-15` 无对应英文 id（该体系写中文「工序」，id 为 `null`）。
   这正是第一步 `DIFF-REPORT.md` 的差异，**选哪套基线会直接决定这些对象能否归类**。
2. **这批卡正文用中文表格**，没有 ASCII 字段名，所以 `stated_field_names` 只有 6 个 frontmatter 顶层键；
   报告里已写明「100% 命中不代表字段体系已被完整验证」。嵌套字段走「短键 → 登记路径后缀同现」观察，不写回卡字段。
3. **关系与图都是如实观测**：621 条正文关系记录（584 命中受控谓词、37 未受控候选），
   5 张卡源稿明写「当前没有正式关系…」，原文已存 `section_notes`，不是漏抽；
   140 条图相关字面观测明确标注「可能含非图示语境，需 Agent 复核」，不视为图示资产。

## 5. 四件需要你知道/确认的事

**① 生效基线还没选。** `active-types.json.active_system_id = null` 是刻意的：脚本不能替你决定
「自己的系统」用哪套。设计史会出现文明、文化、政治主体、建筑，`kds-15` 覆盖更全，但这只是建议。
确认后第二步的 `--mode ingest` 正式建卡才启动。

**② 设计史章节目录当前不在知识库里。** 会话开始扫描时曾观测到 `世界设计史I/II_章节切分` 的章节 PDF；
执行清单脚本时这两个目录已不在路径下（全库 PDF 计数 0）。清单如实记为 `file_count: 0`、
`exists: false`、「原因未判定」，**不沿用旧观测、不补造文件名**。这符合你说「第三步再给章节」的节奏。

**③ 「示例图」不是独立类型。** 四套体系都没有把它列为知识元类型，最接近的真实字段是
`work.image_assets`（INFO-KU L316）和 `sources[].location` 的图号定位。
第三步按**图示证据资产**登记（图号 / 图注 / 所示对象 / 页行定位 / 关联卡），不造图、不造路径、不新造类型；
第四步复核后归类为**资产可用性缺口**（161 条引用缺本地图片文件），仍不新增类型。

**④ 第四步已用另一本真实书生成逐小节台账，但那不是《世界设计史》。**
`ADBook-KU`《装饰艺术运动》的中文目录 `ADB03.md` 真实存在，
第四步按目录逐字行号生成 **85 行章→节→小节台账**（68 个最细小节），
第 2 章 5 个节、第 3 章 11 个节（含「九、窗外的天空：伊拉克」）都能逐行核对。
但该批次 `stage = step-1-type-adaptation`、`no_units = true`，**三类提取列全部「未提取」**。
《世界设计史》章节交付后，同一生成器会为设计史生成真实台账行。详见 `04-boundary/README.md` 第 3 节。

## 6. 你要求的精读标准，已写进第三步契约

- 一章一章精读，按 **章 → 节 → 小节** 逐层处理，不整章粗读后概括；
- 第 2 章「美索不达米亚」这类**每一个小节**都精读提取，全书照同一粒度，有逐小节覆盖台账；
- 每小节提取三类：**知识元**、**知识关系**、**示例图**；
- 不编造：来源没说的不写，未知写「未核 / 未载 / 不适用」，引文逐字，图不存在不造图注。

详见 `contracts/four-step-contract.md` 第 3 节。第三步已把这套标准写成 `workflow-baseline.json`
的 5 条用户硬约束（U1–U5），并实现章/节/小节切分、覆盖台账与逐小节任务单生成。
结构探测算法用真实 `examples.md`（188 个标题、层级 1/2/3 = 1/46/141）跑通 dry-run，
但**设计史章节仍未交付，真实章节上的切分与提取尚未验证**。

## 7. 第三步实际结果与第四步接口

### 7.1 第三步：适配的是「流程」，不是知识元

严格按手册 8.5、L638–639 与 `.agents/pipeline.md` 的 L0/L1/L2/L3 风险分级，把调整分三类：

| 类 | 内容 | 风险 | 自动生效 | 本轮结果 |
|---|---|---|---|---|
| A 机械参数 | 标题层级映射 / 批次大小 | L0 | ✅ 留痕可回滚 | **0 条**（无真实章节结构可观测，不猜测） |
| B 语义 / 规则 | 类型、字段、谓词、准入、关系判读、图示归类 | L2/L3 | ❌ 只提案 + 授权 | **8 条提案，0 条实施，当前可授权 0 条** |
| C 锁定项 | 规范绑定值（行号定位、20 KU 门槛）与用户硬约束 | — | ❌ 只报告 | 10 个参数已分类标注 `origin` |

关键结论：

- 38 个规则锚定在**运行时**从 7 份真实文件解析行号，不硬编码；`validate_workflow.py` 逐条复现。
- 10 条信号全部来自第一/二步真实产物；`P-04` 的 `friend_of=6`、`holder_of=7` 只达到
  手册 L537 的**再评估线**，`threshold.met = true` 不等于可实施——提案专门写了 `met_means` 与 `apply_blockers`。
- 授权门禁自测：`--approve P-04` 与无 `--approve` 均被 `DENIED`，两次尝试如实留在 `authorization-log.md`。
- 覆盖台账 `NO_INPUT`、0 行；**「美索不达米亚」只被当作粒度例子，未登记为真实小节**。
- 引擎无法分辨 CLI 调用者身份，`--approve` 只是显式授权标志，不是身份凭证。

### 7.2 第四步（已实现并回归 PASS）

以**真实批次**为审查输入，不再是空转：`ArtDeco-KU` 的 56 张卡 / 11 条候选关系 /
527 条图示行，加上 `ADBook-KU` 的真实中文目录、第三步 8 条未授权提案、第二步 selftest 缺口池。

| 产物 | 结论 |
|---|---|
| 类型边界 | 15 类注册 / 11 类实际使用；4 类未用；4 类 `id = null` 保持不补；P4 判定问 11/11 与注册表逐字一致 |
| 门槛 | 新类型 0 / 字段 0 / 谓词 0；「设计」3 条跨 3 来源仅 `reassessment_only`；selftest 谓词不混算 |
| 发现 | 56 卡数值 ≥20 但 `triggered = false`（纯语义推理）；0 个 Topic/Theme/Dimension/Domain 节点 |
| 图谱 | `NOT_READY`：11 条关系全 `pending`、无正式 relations.json、结构节点 0 |
| 图示 | 161 条未定位引用是**资产可用性缺口**，不新增类型 |
| 逐小节台账 | 《世界设计史》0 行；`ADBook-KU` 真实目录 85 行、68 个最细小节，三类提取全部「未提取」 |

`validate_boundary.py` = PASS（42 锚定 / 440 条 SourceRef / 0 错误）。
本步 0 晋升、0 删除、0 结构节点；`--mode close-loop` 如实返回 `DENIED`。
**机械 PASS 不等于语义正确**——脚本不判 P4 相邻类型、不判关系方向与成立、不判类型归属与准入、
不判知识结构的研究问题，也不校验授权人身份。
