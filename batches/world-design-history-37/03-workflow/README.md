# 第三步 · 自动化适配工作流调整

**Art Deco 文献批次**　[工作台](实源工作流/工作台.md) · [使用说明](实源工作流/使用说明.md) · [第四步边界审查](../04-boundary/README.md)。原有入口新增 `--mode library` 和 `--mode library-check`。下文的章节清单及零行统计属于原基线回归，且只针对《世界设计史》。

**状态：引擎已实现、用第一/二步真实产物回归并校验 PASS。真实《世界设计史》已交付（45 章），覆盖台账 1071 行、`READY_FOR_AGENT_READING`；discovery 层已完成（第一/二步真实书链路），正式语义精读与建卡仍待 Agent + 用户确认基线。本目录不预写任何章节提取结果。**

> 第三步适配的对象是**阅读提炼流程本身**，不是知识元：
> 把流程变成可版本化、可观测、可调整的对象，并严格区分「机器能自动改的」与「必须人裁决的」。

## 1. 核心设计：三类调整，两条门禁

依据手册 8.5（L529–541）、L638「先报告，不回写」、L639「用户授权后回写」，
以及副本 `.agents/pipeline.md` 第五节 L84–L87 的 L0/L1/L2/L3 风险分级：

| 类 | 内容 | 风险 | 是否自动生效 | 依据 |
|---|---|---|---|---|
| **A 机械参数** | 标题层级映射、定位单位、批次大小等执行参数 | L0 | ✅ 可自动，但必须留 `before/after/rollback_to` + 真实结构观测证据 | 手册 L614；pipeline L84「L0 机械检查/索引：允许全量自动化」 |
| **B 语义 / 规则** | 类型、字段、谓词、准入判定、关系判读、图示归类、流程节点 | L2 / L3 | ❌ 只生成提案，必须 `--approve` 显式授权 + 8.5 门槛 | 手册 L535–537、L557；pipeline L86–L87；`apply-gates.md` L14 |
| **C 锁定项** | 规范绑定值（`line` 定位、20 KU 门槛）与用户硬约束（逐小节精读、三类产出） | — | ❌ 只报告，不得调整 | 手册 L614、L557；用户本轮指令 U1–U5 |

**红线**：`pipeline.md` L76「不得建立自动决定语义的通用 writer」；
`state-honesty.md` L23「禁止把『脚本检查通过』解释为知识成立」；
`system-review/SKILL.md` L40「用户确认采纳后才路由 system-upgrade」、L73「未经确认不得把建议记为 implemented」。

## 2. 目录与产出

```
03-workflow/
├── README.md                          本说明
├── workflow.schema.json               产出结构契约 + 8 条硬规则
├── config/
│   ├── rule-sources.json              7 份真实规则文件 + 38 个 anchor（运行时解析行号，不硬编码）
│   └── workflow-baseline.json         v0.1 基线：12 个流程节点 / 10 个参数 / 5 条用户硬约束
├── scripts/
│   ├── adapt_workflow.py              主引擎（run / chapters / apply / anchors）
│   └── validate_workflow.py           机械校验
├── versions/
│   └── workflow-v0.1.json             基线快照（含 38 条已解析 SourceRef + 配置 sha256）
├── observations/  signals.json / SIGNALS.md              12 条真实调整信号（含真实书交付/发现台账 SIG-11/12）
├── proposals/     CHANGE-PROPOSALS.json / .md            10 条 B 类提案（全部未实施）
├── chapters/      COVERAGE-LEDGER.md / ledger.json / TASK-QUEUE.md   逐小节覆盖台账
└── reports/       mechanical-adaptations.json / adaptation-log.md /
                   run-status.json / validation.* / authorization-log.md
```

## 3. 怎么跑

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/03-workflow/scripts"
python -X utf8 adapt_workflow.py --mode anchors     # 只验证 38 个规则锚定能否在磁盘命中
python -X utf8 adapt_workflow.py                    # 默认 run：全量观察 + 提案 + 台账 + 基线快照
python -X utf8 adapt_workflow.py --mode chapters    # 只重建逐小节覆盖台账
python -X utf8 adapt_workflow.py --mode apply --proposal P-04 --approve   # 授权（当前必被拒绝）
python -X utf8 validate_workflow.py                 # 必须 PASS
```

环境：Python 3.13，只用标准库。重跑幂等（除时间戳），且不会抹掉已有授权历史。

## 4. 真实回归结果（本次磁盘事实）

| 项目 | 结果 |
|---|---|
| 规则锚定 | 38 个全部实时命中，0 错误、0 警告；每条带 `path + sha256 + line + 逐字 quote` |
| 调整信号 | **12 条**，来自第一/二步真实产物与真实书链路（31 个观测值可重算）；`SIG-02/11/12` 随真实书到位更新 |
| B 类提案 | **10 条**，`applied = 0`、**当前可授权 = 0**；P-02/P-04/P-09/P-10 量化门槛达成但有语义阻断项，仍不可授权 |
| A 类自动调整 | **1 条**：`segmentation.heading_levels` `[1,2,3]`→`[1,2]`，基于真实第8章 70 个标题的机械观测，带 before/after/rollback + 逐字证据；只改机械参数，不碰语义 |
| 结构探测 dry-run | `examples.md` 真实测出 188 个标题（算法验证，非章节结果）；真实书结构探测选标题数最多的第8章，不取目录页/序 |
| 覆盖台账 | `READY_FOR_AGENT_READING`，**1071 行**（真实 45 章 `full.md`）；提取列全 `not_started`，不预写提取结果 |
| 机械校验 | `PASS`：1225 条 SourceRef 复现、38 个锚定复核、31 个观测值重算、2 条机械记录、10 提案 / 3 门槛核 |
| 授权门禁自测 | `--approve P-02/P-09` → `DENIED`（真实书 discovery 是事实记录，语义精读需 Agent + 用户确认）；`--approve P-04` → `DENIED`（仅达再评估线）；无 `--approve` → `DENIED`。如实留在 `authorization-log.md` |

## 5. 10 条提案（全部未实施）

| 提案 | 状态 | 门槛 | 可授权 |
|---|---|---|---|
| P-01 选定生效基线后锁定映射 | `blocked` | 否 | 否 |
| P-02 章节到位后登记与切分（已完成 discovery 层） | `candidate` | 是（45 章） | 否（需 Agent 语义精读） |
| P-03 类型覆盖差异只入 Other 池 | `candidate` | 否 | 否 |
| P-04 谓词达标项只进「再评估」 | `needs_evidence` | 是（2 项） | 否 |
| P-05 字段缺口 0 项 | `no_delta` | 否 | 否 |
| P-06 示例图维持证据资产登记 | `no_delta` | 否 | 否 |
| P-07 增量发现保持未触发 | `deferred` | 否（0/20） | 否 |
| P-08 规则同步（事实同步，非规则变更） | `candidate` | 否 | 否 |
| P-09 真实书 discovery 纳入 8.2 流程，语义精读待 Agent | `candidate` | 是（1034 段） | 否（B 类不自动生效） |
| P-10 建卡 blocker 更新为「基线未选 + 语义裁决未做」 | `candidate` | 是（45 章） | 否（需用户确认基线） |

**门槛达成 ≠ 可实施**：`P-04` 的 `threshold.met = true` 只表示达到手册 L537「≥5 条或跨 3 来源再评估」的**再评估线**，
不表示谓词可转正。两条证据来源同属一个 selftest 语料文件，未经 Agent 逐条语义复核与用户裁决，因此 `apply_allowed = false`。

## 6. 真实章节处理顺序（1–3 已完成，4–6 待 Agent + 用户）

1. ✅ `sources/scan_chapter_sources.py` 已登记 45 个真实章节文件名（不读内容）；
2. ✅ `--mode run` 已探测真实标题层级（第8章 70 标题，层级 `[1,2]`），并完成 1 条 A 类机械参数适配（留痕可回滚）；
3. ✅ `--mode chapters` 已生成 1071 行覆盖台账 + 精读任务，`READY_FOR_AGENT_READING`，不抽样、不漏节；
4. ⬜ Agent 逐小节执行提示词 1/2/3（手册 L675+），三类产出各自带来源定位：
   知识元 / 知识关系 / 示例图（图号、图注原文、所示对象、页行定位、关联卡）；
5. ⬜ 用户确认基线后 `--mode ingest --system <已确认体系>` 正式建卡；
6. ⬜ 回写台账三格状态 → `validate_units.py` + `validate_workflow.py`；新缺口进第四步。

> 用户举例的「第 2 章 美索不达米亚」是真实小节：`世界设计史I_解析结果/6第2章早期文明/full.md` L9，
> 已在 `02-units/book-adaptation/` 发现台账中登记（8 对象候选 / 19 关系候选 / 4 图注候选）。
> 这是 discovery 候选，不是已建卡的知识元。

## 7. 硬边界与未校验

- 未改动 `01-types/` / `02-units/` 的任何规则或数据；未生成任何《世界设计史》知识元。
- 版本快照不覆盖历史：v0.1 保留；只有显式授权才生成 v0.2 并写 `versions/CHANGELOG.md`。
- 引擎无法分辨 CLI 调用者身份，`--approve` 记录的是**显式授权标志，不是身份凭证**。
- 机械 PASS 不等于语义正确。未校验：提案是否合理、621 条关系是否成立、140 条图观测是否真为示例图、
  基线选哪套、章节精读结果。见 `reports/validation.md` 第 3 节。

详细接口见 `contracts/four-step-contract.md` 第 3 节；技能定义见 `skills/03-adapt-workflow/SKILL.md`。
