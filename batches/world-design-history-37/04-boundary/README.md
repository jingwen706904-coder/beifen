# 第四步 · 知识元类型的边界审查与发现

**Art Deco 逐篇精读**　[打开 20 篇精读批次](batches/ArtDeco-精读/目录.md)。逐节阅读对应行号、对象、关系和原 PDF 图证。运行 `python -B -X utf8 scripts/adapt_boundary.py --mode papers-check` 核对来源与结果。下文统计对应第四步引擎的原回归产物。

**状态：引擎已实现，并用知识库里真实存在、真实执行过的 `ArtDeco-KU` 文献批次完成回归；`validate_boundary.py` = PASS。本步 0 晋升、0 新类型/字段/谓词、0 结构节点，未改动任何源文件或前三步注册表。**

> 本步适配的对象是**类型体系自身的边界**：哪些类型真的被用到、相邻类型怎么区分、
> 缺口够不够门槛、知识结构与图谱能不能涌现。它不产出新的知识元，也不替 Agent 做语义裁决。

## 0. 一个必须先说清的磁盘事实

会话前期扫描时「全库 0 个 PDF、章节目录不存在」的判断**只对《世界设计史》章节成立**。
本轮复核发现知识库里已存在一整套**真实执行过的精读产物**（不是本步生成、不是回归夹具）：

| 真实产物 | 位置 | 内容 |
|---|---|---|
| 文献批次 | `02-units/batches/ArtDeco-KU/` | 20 篇来源、63 行分类账（56 admit / 4 pending / 3 reject）、56 张正式卡、11 条关系候选、7 项待核 |
| 逐段工作台 | `03-workflow/实源工作流/` | 339 个阅读段 / 7942 行、527 条图示行（366 图注 + 161 图像引用）、2 段三项复读记录、5 项已发生的流程调整 |
| 真实书级批次 | `02-units/batches/ADBook-KU/` | 另一本真实书《装饰艺术运动》：`ADB01–ADB10.md` 章节转写、真实中文目录 `ADB03.md`、55 条类型锚点、497 条图注；`no_units = true`（只做完类型适配） |

因此第四步**不是空转回归**：审查输入是真实批次，结论可逐行回查。
但它是**装饰艺术论文批次**，README 明写「未做逐小节穷尽提取」，`status.json` 里 `chapters: 0`；
**它不是《世界设计史》的章节精读**，本步不把 339 段冒充章节覆盖台账。

## 1. 四份审查产出

| 产出 | 内容 |
|---|---|
| `reviews/TYPE-BOUNDARY-REVIEW.md` | 类型覆盖、P4 判定问对照、5 组相邻类型对、Other 池 |
| `reviews/THRESHOLD-AUDIT.md` | 五类门槛核算：新类型 / 字段 / 谓词 / 20 KU / 图示资产 + 第三步提案准入 |
| `pools/BOUNDARY-POOLS.md` | 32 条缺口池，带生命周期（`in_pool` / 不删除 / 可复活 / `superseded` 替代） |
| `discovery/DISCOVERY-STATE.md` | 五层发现状态 + **知识图谱就绪状态** |
| `chapters/CHAPTER-COVERAGE.md` | 章 → 节 → 小节覆盖台账：《世界设计史》`NO_INPUT` / 0 行；`ADBook-KU` 真实目录 **85 行**（最细小节 68 行） |
| `reports/CLOSURE.md` | 闭环状态：无裁决 → 不回第一步重跑 |

## 2. 从真实批次读出的结论（全部可重算）

- **类型覆盖**：第一步 `kds-15` 注册 15 类，本批实际用 11 类；未用 `家族 / 政治主体 / 文明 / 档案`。
  未使用 ≠ 应删除（P8 进池不删除）。
- **英文 id 边界**：`文化 / 建筑 / 观念 / 工序` 在第一步注册表里 `id = null`（规范没写），
  但真实批次用中文类型名建了 14 张卡。本步**不按常识补 id**。
- **P4 判定问 11/11 逐字一致**：第一步注册表的 `admission_test` 与批次 `catalog.jsonl` 的
  `type_test` 完全对应（如建筑＝「被建造、不可移动、可进入」）。判定问本来就存在，第四步无需另造。
- **5 组相邻类型对**（建筑↔作品、术语↔观念、文化↔事件、出版物↔作品、地点↔建筑）
  全部 `pending_agent_review`，`single_discriminating_question = null` —— 是否构成相邻类型、
  用一个什么问题区分，是 Agent 的 P4 语义裁决，脚本不写。
- **门槛全部不转正**：新类型 0、字段 0、谓词 0。4 pending + 3 reject 是证据不足/仅提及，进 Other 池；
  11 条候选关系里「设计」3 条、跨 3 个独立来源组，命中手册 L537「跨 3 来源**再评估**」，
  工作台原文也写「进入关系复核」——**只到再评估，不等于转正**。
- **selftest 不混算**：第二步 `examples.md` 的 18 个谓词、6 项类型差异是另一批语料、不同独立性组，
  只入池留痕，`counted_toward_threshold = false`，不拿它凑门槛。
- **20 KU 未触发发现**：56 张 admit 卡在数值上 ≥20，但 `triggered = false`。
  手册 P7 / L817 要求纯语义推理，副本 `evolve-hierarchy` L26 / L32 禁止数量阈值自动晋升、
  禁止脚本决定 placement。本步 0 个 Topic/Theme/Dimension/Domain 节点。
- **示例图是资产缺口，不是类型缺口**：161 条图像引用缺的是转写目录里的真实图片文件
  （已定位本地图像 0 个），不是「现有字段无法表达」。归类为
  `asset_availability_gap_not_type_gap`，不造图、不造路径、不新增类型。
- **图谱 `NOT_READY`**：11 条关系仍全为 `pending`，无正式 `relations.json`，结构节点 0，
  KU 无 Topic membership。手册 L184 要求关系门禁通过才导出 graph.html；
  副本 knowledge-graph L66 规定缺层级的 KU 显示「待组织」，不得为布局推断归属。本步不造节点/边/HTML。
- **基线分两套**：批次自带 `system_id: kds-15`，但全局 `active-types.json.active_system_id` 仍为 `null`。
  本步**不替用户把全局改成批次取值**。

## 3. 你要求的逐章逐小节精读（本步接成可执行链路）

**先分清两本书**：

| 书 | 状态 | 行数 |
|---|---|---|
| 《世界设计史》 | `NO_INPUT`（`book_root = null`、`chapter_pdf_count = 0`） | **0 行**，不生成任何章名/节名/小节名 |
| 《装饰艺术运动 ART DECO》（`ADBook-KU`，另一本真实存在的书） | `STRUCTURE_ONLY`：真实目录 `ADB03.md` 已解析 | **85 行**，其中 68 个最细小节 |

**本轮新增的真实台账**：`ADBook-KU/02-sources/ADB03.md` 是原书中文目录，
逐字含「第1章…第5章 → 一、二、三… → （一）/1./(1)」三级结构。
第四步按目录真实行号 + 页码 + 转写文件映射生成每个小节一行，
列：书 / 章 / 节 / 小节 / 目录页 / 目录行 / 转写文件 / 知识元 / 关系 / 示例图 / 状态。
**三类提取列一律「未提取」** —— 该批次 `stage = step-1-type-adaptation`、`no_units = true`，
只做完类型适配、尚未建卡，不能把它说成已精读。
每行的标题、页码、行号都带 `sha256 + 逐字 quote`，校验器逐条复现。

这恰好是你要的粒度样板：**第 2 章「开端：巴黎国际博览会·1925」下 5 个节各一行，
第 3 章「地域展开（上）」下 11 个节（含「九、窗外的天空：伊拉克」）逐节成行，
全书 85 行不漏节**。目录换行续行不擅自拼接，未匹配的续行如实跳过。

**《世界设计史》章节一到就执行**（`--mode chapters`）：

1. 把 `03-workflow/实源工作流/配置.json` 的 `book_root` 指向图书根目录；
2. 目录按真实实现 `workflow.py` L186–193：`BOOK_ROOT/*_解析结果/第N章/full.md`，
   原本对照 `BOOK_ROOT/*_章节切分/*.pdf`；
3. 引擎按 Markdown 标题层级切 **章 → 节 → 小节**，每个最细小节生成一行；
4. 三类提取列初值一律「未提取」，由 Agent 逐小节精读后登记；
5. 全书所有章节同一粒度，逐行可核对，不漏节；
6. 「第 2 章 美索不达米亚」这类例子下每个小节都要处理，不抽样、不合并。

用户硬约束 U1–U5 已写入 `workflow-baseline.json`，本步原样载入覆盖台账。

> **《世界设计史》章节仍未交付**，因此设计史侧的台账是 0 行、章节切分器在真实设计史章节上
> **未验证**；已有的 339 段是论文逐段精读的真实样板，不冒充章节覆盖。

## 4. 怎么跑

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/04-boundary/scripts"

python -X utf8 adapt_boundary.py --mode anchors      # 42 个规则锚定是否唯一命中
python -X utf8 adapt_boundary.py                     # 全量审查（run）
python -X utf8 adapt_boundary.py --mode chapters     # 只刷新章节覆盖台账
python -X utf8 adapt_boundary.py --mode close-loop   # 无裁决时一律 DENIED
python -X utf8 validate_boundary.py                  # 必须 PASS
```

**当前回归结果**：42 个规则锚定运行时从 8 份真实文件解析行号；440 条 SourceRef 逐条回磁盘复现；
门槛行 8 行、缺口池 32 条、相邻类型对 5 组、章节台账 85 行全部重算一致；**0 错误、PASS**。

## 5. 门禁与硬边界

- 每条观测带 `path + sha256 + 真实行号 + 逐字 quote`；锚定文本找不到或不唯一即终止。
- `promoted_count = 0`；新类型/字段/谓词/结构节点全为 0；缺口池 0 删除、0 晋升。
- 门槛命中只写 `reassessment_only`，绝不写 `promoted` / `applied` / `implemented`。
- 第三步 8 条 B 类提案全部未授权、可授权 0 条 → 进入本步审查 0 条。
- 《世界设计史》章节未交付时该侧 `NO_INPUT`、0 行；
  `ADBook-KU` 的 85 行是**真实目录结构台账**（三类提取仍为「未提取」），
  不把论文逐段台账或他书目录冒充《世界设计史》章节精读结果。
- 只有用户显式裁决且**改动类型注册表**时，才回第一步重跑
  `adapt_types.py` + `validate_types.py` 形成闭环；`--mode close-loop` 当前 `DENIED`。
- 不改写任何源文件、既有知识卡、`01-types/registry` 或第三步提案状态。

## 6. 机械校验未覆盖的语义（留给 Agent 与用户）

1. 5 组相邻类型的 P4 单一区分判定问；
2. 11 条候选关系的端点、方向、是否成立（尤其「设计」3 条）；
3. 161 条图像引用能否对应到原 PDF 图版；
4. 56 张卡的类型归属与准入是否正确；
5. Topic/Theme/Dimension/Domain 的研究问题与共现稳定性；
6. 用户身份与授权真实性。

**机械 PASS 不等于语义正确**：手册 L439「审阅完成 ≠ 支持成立」、
副本 `state-honesty.md` L23「禁止把『脚本检查通过』解释为知识成立」。

接口见 `contracts/four-step-contract.md` 第 4 节；技能定义 `skills/04-boundary-review/SKILL.md`。

## 7. 逐小节精读（真实书接入，全书同粒度）

第 2 节之前的所有结论建立在**论文批次**上。本节是真实书接入后的补充：
《世界设计史》两卷 37 章、`full.md` 按 `## ` 切成 **729 个正文章小节**
（参考文献区的 `## 文献综述 / 著作 / 论文 / 网络资料` 不计），
一章一章读、一节一张卡，不抽样。

| 产物 | 位置 | 说明 |
|---|---|---|
| 阅读工作单 | `close-reading/workorders/chNN.json` | 每小节的行区间、逐字标题、逐字正文（带行号）、图注、图片资产 |
| 精读卡 | `close-reading/extracts/chNN.json` | 知识元 + 知识关系 + 示例图 + 边界疑点，每条带行号与逐字引文 |
| 阅读规范 | `close-reading/READING-SPEC.md` | 15 类标签、67 条正式谓词、evidence 规则、7 条不许 |
| 覆盖台账 | `chapters/CHAPTER-COVERAGE-CLOSE.md` | 章 → 小节 → 知识元 / 关系 / 图 / 疑点 |
| 类型边界 | `reviews/TYPE-BOUNDARY-REVIEW-CLOSE.md` | 15 类实测用量、pending 分布、未用类型 |
| 门槛核算 | `reviews/THRESHOLD-AUDIT-CLOSE.md` | 新类型 / 字段 / 谓词 / 20 KU / 图资产 |
| 缺口池 | `pools/BOUNDARY-POOLS-CLOSE.md` | 按 kind 归并，进池不删除 |
| 发现状态 | `discovery/DISCOVERY-STATE-CLOSE.md` | 图谱就绪度 + 谓词使用 |
| 候选图 | `graph/chNN-graph-candidate.html` | 逐章 KU 关系图（**候选图**，不是 graph.html） |

### 链路（四步命令）

```bash
python -B -X utf8 04-boundary/scripts/build_reading_packets.py     # 书 → 工作单（37 章 729 小节）
python -B -X utf8 04-boundary/scripts/validate_close_read.py       # 逐条回磁盘复现引文
python -B -X utf8 04-boundary/scripts/aggregate_close_read.py      # 汇总审查 / 门槛 / 池 / 发现
python -B -X utf8 04-boundary/scripts/render_close_read.py         # 渲染 md
python -B -X utf8 04-boundary/scripts/build_graph_candidates.py    # 逐章候选图
```

### 与旧结论的关系

- 旧结论（论文批次 11 类、56 卡、11 关系）**不废止**，仍是有来源的独立证据；
- 新结论（真实书 729 小节）是**同粒度全覆盖**，两者分开计数，不合并凑门槛；
- 精读卡不建正式卡、不写 `status: active`、不改 `01-types/registry`；
  它产出的是**候选知识元 + 候选关系 + 边界疑点**，仍由准入与 P4 裁决。
- 图谱只到「KU 关系候选图」：没有 Topic membership、没有 Topic/Theme/Dimension/Domain 节点，
  按副本 `knowledge-graph` 规定，缺层级的 KU 标「待组织」，不导出 `graph.html`。
