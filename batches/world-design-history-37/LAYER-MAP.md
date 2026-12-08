# 层级对应表：my-agent 目录 → 仓库七层

本库每个批次内部沿用同一套七层编号（`batches/book-2012/` 即为范例）：
`01-rules` / `02-sources` / `03-knowledge` / `04-processing` / `05-scripts` / `06-workflow` / `07-boundary`。

本批次因为脚本按相对路径硬寻址（`REPO = Path(__file__).parents[2]` 再拼 `01-types`–`04-boundary`），
物理目录名保持不变；下表的「对应层级」是归类依据，不是改名建议。

## 一、逐目录对应（文件数为磁盘实测，合计 789 + 根文件 9 = 798）

| 物理目录 | 对应层级 | 具体内容 | 文件数 |
|---|---|---|---:|
| `01-types/registry/` | 01-rules | `kds-15.json`、`info-ku-8.json`、`pnp-9.json`、`wf-v4.0-8.json`、`active-types.json`、`TYPE-FIELD-TABLE.md`、`DIFF-REPORT.md`、`README.md` | 8 |
| `01-types/book-adaptation/` | 01-rules | 《世界设计史》书级类型适配注册表与报告 | 10 |
| `01-types/*.json`（3 个） | 01-rules | 适配配置、来源注册、类型 schema | 3 |
| `01-types/scripts/`、`01-types/reports/` | 05-scripts / 04-processing | 第一步脚本与校验报告 | 6 |
| `sources/` | 02-sources | `chapter-inventory.json`（37 章 / 729 节登记）、扫描脚本 | 2 |
| `02-units/units/`、`corpus/`、`reports/` | 03-knowledge / 04-processing | 知识元卡位、18 张语料回读夹具、缺口池与字段观察 | 28 |
| `02-units/batches/ArtDeco-KU/` | 03-knowledge（源工程） | 20 篇 Art Deco 论文批次；已发布版见顶层 `03-knowledge/units/` | 146 |
| `02-units/batches/ADBook-KU/` | 03-knowledge（源工程） | 《装饰艺术运动》书批；已发布版见 `batches/book-2012/` | 283 |
| `02-units/book-adaptation/` | 03-knowledge / 04-processing | 《世界设计史》书级对象、关系、图注、覆盖全量产物 | 12 |
| `02-units/scripts/` | 05-scripts | 第二步脚本 | 2 |
| `03-workflow/config/`、`versions/` | 06-workflow | 工作流基线与版本快照 | 3 |
| `03-workflow/observations/`、`proposals/`、`scripts/`、`reports/` | 06-workflow / 04-processing | 观测、提案、适配脚本、报告 | 12 |
| `03-workflow/chapters/`、`实源工作流/` | 06-workflow | 逐小节覆盖台账（1,071 行 READY_FOR_AGENT_READING）、实源工作台 | 38 |
| `04-boundary/close-reading/` | 07-boundary（精读层） | **全书核心成果**：37 份精读卡 + 37 份工作单 + 规范 + 目录与进度 | 79 |
| `04-boundary/chapters/`、`reviews/`、`pools/`、`discovery/` | 07-boundary | 覆盖台账、类型边界审查、疑点池、发现状态 | 23 |
| `04-boundary/graph/` | 07-boundary | 37 张章节候选图（HTML） | 37 |
| `04-boundary/batches/ArtDeco-精读/` | 07-boundary | Art Deco 论文批次的精读目录与类型边界 | 76 |
| `04-boundary/reports/` | 04-processing | 聚合、校验总表、门槛体检 | 6 |
| `04-boundary/scripts/`、`config/` | 05-scripts | 第四步与全书精读全套脚本 | 9 |
| 各层根文件（`AGENTS.md`、`README.md`、`02-units/README.md`、`source-manifest.json`、`unit-card.schema.json`、`03-workflow/README.md`、`workflow.schema.json`、`04-boundary/README.md`、`boundary.schema.json`） | 批次公共 | 项目说明与四层 schema | 9 |
| `contracts/` | 批次公共 | 四步契约、不编造规则 | 2 |
| `skills/` | 批次公共 | 四个可复用技能说明（适配类型 / 适配知识元 / 适配工作流 / 边界审查） | 4 |

## 二、和其它批次的关系

| 批次 | 来源 | 卡数 | 本批是否改动它 |
|---|---|---:|---|
| `art-deco`（顶层 `03-knowledge/units`） | 20 篇 Art Deco 论文 | 56 | **否** |
| `book-2012`（`batches/book-2012`） | 《装饰艺术运动》2012 | 105 | **否** |
| `design-history-16`（`01-rules`、`03-knowledge/candidates` 等） | 16 篇设计史论文 | 0（仅发现层） | **否** |
| `world-design-history-37`（本批次） | 《世界设计史》I、II 两卷 | 12,537 知识元 | — |

四条线共用 `01-rules` 里的四套体系，但**各自成批、不合并、不交叉覆盖**；
本批次没有改写任何既有批次的文件，只在仓库根 `README.md` 增加一行入口。

## 三、内容一致性

- 本批次 798 个文件里，**280 个文件的内容与仓库既有文件逐字节相同**
  （主要是 `02-units/batches/ADBook-KU/` 与 `batches/book-2012/` 同源、四套注册表与 `01-rules/design-history-16/registry/` 同源）。
  这些文件在 Git 里按内容寻址复用同一个 blob，不重复占用空间，但因路径不同仍单独成条。
- 其余 518 个文件是本次新增，逐文件 sha256 记录在工作单的 `source.sha256` 与 `04-boundary/reports/CLOSE-READ-VALIDATION.json`。
