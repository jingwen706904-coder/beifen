---
name: adapt-workflow
description: 第三步技能：把阅读提炼工作流本身变成可版本化、可观测、可调整的对象；从真实执行痕迹派生调整信号，机械参数自动适配留痕可回滚，语义/规则调整只生成提案且必须显式授权。
trigger:
  - 用户要求「自动化适配工作流调整」「调整提炼流程」「工作流复盘」
  - 章节交付后需要生成逐章逐小节提取台账与精读任务单
  - 需要审查规则锚定、调整提案、8.5 门槛或授权门禁
stage: 3
status: implemented_engine_regression_pass
next_hop: boundary-review（第四步，尚未实现）；正式建卡回 02-units；类型注册表改动回 01-types
---

# adapt-workflow · 工作流自动化适配

## 1. 这个技能做什么

它适配的对象是**流程**，不是知识元。把手册第八章「工作流」、8.5「工作流如何调整」和用户指定的精读标准
变成一份带溯源的工作流基线，再用第一/二步的真实执行痕迹驱动调整：

```
7 份真实规则文件 → 38 个 anchor 实时解析行号 → workflow-v0.1.json 基线快照
第一/二步真实产物 + 真实书链路 → 12 条调整信号 → 10 条 B 类提案（不自动生效）
真实章节结构观测 → A 类机械参数适配 1 条（层级 [1,2,3]→[1,2]，留痕可回滚）
真实章节文本（45 章）→ 章→节→小节覆盖台账 1071 行 + 逐小节精读任务单
                  → validate_workflow.py（PASS / FAIL）
```

**分工**：脚本做确定性重复工作（锚定解析、信号统计、门槛重算、切分、留痕、校验）；
Agent 做语义判断（提案是否合理、关系是否成立、图观测是否真为示例图）；
用户做裁决（基线、规则采纳、授权）。

## 2. 输入

| 输入 | 文件 | 要求 |
|---|---|---|
| 规则权威 | `03-workflow/config/rule-sources.json` 登记的 7 份文件 | 只登记真实路径；anchor 在磁盘找不到即终止，不沿用历史行号 |
| 工作流基线 | `03-workflow/config/workflow-baseline.json` | 12 节点 / 10 参数 / 5 条用户硬约束，每条带 anchor_id 或标明 origin |
| 执行痕迹 | `01-types/reports/*`、`02-units/{corpus,reports}/*`、`sources/chapter-inventory.json` | 只读；缺失即终止 |
| 真实卡语料 | `02-units/corpus/units/*.json`（18 张） | 用于重算 corpus_counts，不引用报告里的数字 |
| 章节来源 | `sources/chapter-inventory.json` | `file_count = 0` 时台账必须 0 行 |

参数 `origin` 三种取值必须如实：`spec_bound`（规范写明）、`user_instruction_this_session`（用户本轮指令）、
`engine_default_not_in_source` / `not_stated_in_source`（引擎默认或未给出）。**引擎默认不是知识断言**。

## 3. 执行

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/03-workflow/scripts"
python -X utf8 adapt_workflow.py --mode anchors      # 38 个锚定是否全部命中
python -X utf8 adapt_workflow.py                     # run：全量观察 + 提案 + 台账 + 快照
python -X utf8 adapt_workflow.py --mode chapters     # 只重建覆盖台账
python -X utf8 adapt_workflow.py --mode apply --proposal <id> --approve
python -X utf8 validate_workflow.py                  # 必须 PASS
```

`apply` 的拒绝与成功都写入 `reports/authorization-log.md`，不删除历史。
当前 10 条提案**全部有授权阻断项**，任何 `apply` 调用都会 `DENIED`（这是正确状态，不是故障）。

## 4. 三类调整（决定能否自动生效）

| 类 | 风险 | 自动 | 约束 |
|---|---|---|---|
| A 机械参数 | L0 | ✅ | 必须有真实结构观测；记 `before / after / rollback_to`；只能作用于 `class = A_mechanical_auto_adaptable` 的参数；不得碰类型/字段/谓词/准入语义 |
| B 语义/规则 | L2/L3 | ❌ | 只生成提案；绑定信号 + 规则锚定 + 8.5 门槛；`apply_allowed` 由阻断项计算；`applied` 必须有 `approvals.json` AUTHORIZED 记录 |
| C 锁定项 | — | ❌ | 规范绑定值与用户硬约束，只报告 |

依据（真实行号，运行时解析）：手册 L33 / L37 / L529–541 / L557 / L614 / L638–639；
`.agents/pipeline.md` L76 / L84–L87；`apply-gates.md` L14；`state-honesty.md` L23 / L38；
`system-review/SKILL.md` L40 / L73。

**状态词**沿用 `.agents/pipeline.md` 第三节「统一候选边界」，不新造：
`candidate / needs_evidence / ready_for_review / approved / applied / no_delta / deferred / rejected / blocked`。

## 5. 产出

| 文件 | 内容 |
|---|---|
| `versions/workflow-v0.1.json` | 基线快照：配置全量 + 38 条已解析 SourceRef + `config_sha256`；v0.1 永不覆盖 |
| `observations/signals.json` / `SIGNALS.md` | 12 条信号，每条观测值 + 文件行号 + 逐字原文 + 规则锚定 |
| `proposals/CHANGE-PROPOSALS.json` / `.md` | 10 条 B 类提案：`state` / `threshold` / `met_means` / `apply_blockers` / `rule_refs` |
| `reports/mechanical-adaptations.json` / `adaptation-log.md` | A 类记录：1 条真实章节结构适配（ADAPTED，before/after/rollback + 逐字证据）+ 1 条 NOT_STATED |
| `chapters/COVERAGE-LEDGER.md` / `ledger.json` / `TASK-QUEUE.md` | 逐小节台账与精读任务单（当前 0 行 / 0 任务） |
| `reports/validation.*` | 机械校验报告 |

`met_means` 是刻意加的字段：防止把「门槛达成」误读为「可以实施」。
例如 `P-04` 的 `friend_of=6`、`holder_of=7` 只达到手册 L537 的**再评估线**，不等于谓词转正。

## 6. 章节到位后的接入

1. 重扫 `sources/chapter-inventory.json` → 登记 `source_id / work_id / 独立性组`；
2. `--mode run` 探测真实标题层级分布，必要时做 A 类适配；
3. `--mode chapters` 为每个最细层级小节生成台账行与任务单（**每个小节一条，不抽样**）；
4. Agent 按提示词 1/2/3 逐小节精读，三类产出（知识元 / 知识关系 / 示例图）各自带来源定位；
5. `02-units/scripts/adapt_units.py --mode ingest --system <体系> --source <章节>` 正式建卡；
6. 回写三格状态并跑两个校验器；新缺口进 `04-boundary`（`04-boundary-review` 技能**已实现**，
   会按 8.5 门槛审查但不自动晋升；`ADBook-KU` 真实中文目录已生成 85 行逐小节结构台账）。

示例图按**图示证据资产**登记，不新增类型（四套体系都没有该类型；手册 L535 禁止单案例新增）。

## 7. 硬边界

- 章节 `file_count = 0` 时，台账 0 行、任务 0 个；「美索不达米亚」只是粒度例子，不得写成真实小节。
- 引擎不读取未登记来源、不生成具体知识元、不判类型/准入/关系、不自动改规则。
- 不改动 `01-types/` 与 `02-units/` 的数据；若 B 类提案获授权并改类型注册表，必须回第一步重跑适配与校验。
- `--approve` 只记录 CLI 显式标志，**不校验调用者身份**；这不是身份凭证。
- 机械 PASS 不等于语义正确；校验报告列出 4 项未校验，交 Agent 与用户。
