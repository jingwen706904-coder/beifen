# 第三步 · 工作流调整信号（全部来自真实产物）

> 生成时间：2026-12-07 20:31:36。每条信号的观测值、文件路径、行号与逐字原文见 `signals.json`。
> 这些是**执行痕迹观测**，不是知识结论，也不是已实施的调整。

| 信号 | 类别 | 观测摘要 | 调整类 | 风险级 | 规则依据 |
|---|---|---|---|---|---|
| `SIG-01` | baseline_unset | active_system_id=null | B | L2 | A09@知识蒸馏系统搭建手册(1).md L535 |
| `SIG-02` | chapter_delivered_but_formal_cards_blocked | file_count=45; status="NO_INPUT"; cards_written=0; chapter_file_count=45 | B | L2 | A05@知识蒸馏系统搭建手册(1).md L507, A14@知识蒸馏系统搭建手册(1).md L614 |
| `SIG-03` | selftest_only | cards=18; formal_cards_written=0; decision_summary.pending=18; decision_summary.admit=0 | B | L2 | A16@知识蒸馏系统搭建手册(1).md L619, B09@state-honesty.md L38, B14@SKILL.md L50 |
| `SIG-04` | type_coverage_gap | pools[gap_kind=unmapped_types].count=6 | B | L3 | A09@知识蒸馏系统搭建手册(1).md L535 |
| `SIG-05` | predicate_gap | pools[gap_kind=predicate_gaps].count=18 | B | L3 | A11@知识蒸馏系统搭建手册(1).md L537 |
| `SIG-06` | field_gap_zero | pools[gap_kind=unregistered_fields].count=0 | B | L2 | A10@知识蒸馏系统搭建手册(1).md L536 |
| `SIG-07` | figure_field_observations | pools[gap_kind=figure_field_observations].count=140; figure_observations=140 | B | L3 | A09@知识蒸馏系统搭建手册(1).md L535 |
| `SIG-08` | relation_review_backlog | relation_records=621; controlled_hits=584; uncontrolled_candidates=37; zero_relation_cards=5 | A | L0 | A20@知识蒸馏系统搭建手册(1).md L439, A24@知识蒸馏系统搭建手册(1).md L570, B06@pipeline.md L86 |
| `SIG-09` | discovery_threshold | formal_cards_written=0 | B | L3 | A12@知识蒸馏系统搭建手册(1).md L557 |
| `SIG-10` | mechanical_validation_pass | result="PASS"; status="PASS" | C | L0 | B08@state-honesty.md L23, B10@apply-gates.md L14, A22@知识蒸馏系统搭建手册(1).md L677 |
| `SIG-11` | real_book_type_adapted | status="ADAPTED_NO_SEMANTIC_DECISION"; status="PASS"; stats.refs_ok=2774 | C | L0 | A15@知识蒸馏系统搭建手册(1).md L615, A22@知识蒸馏系统搭建手册(1).md L677 |
| `SIG-12` | real_book_units_discovered | stats.segments=1034; stats.objects=10617; stats.relations=5029; stats.figures=649; stats.cards_built=0; stats.semantic_decisions_made=0; status="PASS" | B | L2 | A15@知识蒸馏系统搭建手册(1).md L615, A16@知识蒸馏系统搭建手册(1).md L619, A20@知识蒸馏系统搭建手册(1).md L439, B10@apply-gates.md L14 |

## 逐条说明

### SIG-01 · 生效基线 active_system_id 仍为 null

- 判定：四套体系并列保存；脚本不替用户裁决。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L2`
- 观测（值 + 磁盘定位）：
  - `active_system_id` = `None` ← `my-agent/01-types/registry/active-types.json` L2 「"active_system_id": null,」
- 规则依据：
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」

### SIG-02 · 真实章节已交付（file_count=45），发现台账已生成，但正式建卡仍 NO_INPUT

- 判定：章节已交付且第一/二步已基于真实书跑通；正式建卡现被『基线未选 + Agent 语义裁决未做』阻塞，不再是『章节未交付』。本节随真实状态更新，不沿用旧观测。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L2`
- 观测（值 + 磁盘定位）：
  - `file_count` = `45` ← `my-agent/sources/chapter-inventory.json` L18 「"file_count": 45,」
  - `status` = `NO_INPUT` ← `my-agent/02-units/reports/ingest-status.json` L8 「"status": "NO_INPUT",」
  - `cards_written` = `0` ← `my-agent/02-units/reports/ingest-status.json` L12 「"cards_written": 0,」
  - `chapter_file_count` = `45` ← `my-agent/02-units/reports/ingest-status.json` L6 「"chapter_file_count": 45,」
- 规则依据：
  - `A05` 8.3 一次完整流程第 1 步 ← `知识蒸馏系统搭建手册(1).md` L507 「1. 登记来源        02-sources/registry.yml」
  - `A14` 按章节切分，以行号为定位单位 ← `知识蒸馏系统搭建手册(1).md` L614 「1. 按章节切分 `full.md`，以行号为定位单位；」

### SIG-03 · 18 张候选卡全部来自 selftest 语料回读，正式卡库 0 张

- 判定：gaps.json 已声明 selftest 不计入正式门槛统计；pending 不是 admit。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L2`
- 观测（值 + 磁盘定位）：
  - `cards` = `18` ← `my-agent/02-units/reports/adaptation-stats.json` L24 「"cards": 18,」
  - `formal_cards_written` = `0` ← `my-agent/02-units/reports/adaptation-stats.json` L28 「"formal_cards_written": 0,」
  - `decision_summary.pending` = `18` ← `my-agent/02-units/corpus/ledger.json` L7 「"pending": 18,」
  - `decision_summary.admit` = `0` ← `my-agent/02-units/corpus/ledger.json` L6 「"admit": 0,」
- 规则依据：
  - `A16` 分类账三态与 reject 记 mention ← `知识蒸馏系统搭建手册(1).md` L619 「**检查点**：分类账（`04-processing/catalog/`）记录 admit / pending / reject；reject 记 mention。」
  - `B09` 计划/候选不是知识裁决 ← `COPYS(1)/knowledge-distillation-workflow/.agents/guards/state-honesty.md` L38 「- `plan.json` = 执行计划，不是知识裁决。」
  - `B14` 零候选不得标为 applied ← `COPYS(1)/knowledge-distillation-workflow/.agents/skills/07-output/retrospect/SKILL.md` L50 「- 不把零候选输出标为 `applied` 或旧值 `filed_back`。」

### SIG-04 · 类型覆盖差异：6 项 type@system 无对应类型 id

- 判定：先入 Other 池；不得为单个案例新增类型。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L3`
- 观测（值 + 磁盘定位）：
  - `pools[gap_kind=unmapped_types].count` = `6` ← `my-agent/02-units/corpus/gaps.json` L16 「"count": 6,」
- 规则依据：
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」

### SIG-05 · 谓词缺口池 18 项，其中 2 项达到 ≥5 条再评估线

- 判定：达标只意味着「再评估」，不是转正；且全部来自 selftest 单一语料文件。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L3`
- 观测（值 + 磁盘定位）：
  - `pools[gap_kind=predicate_gaps].count` = `18` ← `my-agent/02-units/corpus/gaps.json` L72 「"count": 18,」
- 规则依据：
  - `A11` 8.5 谓词缺口攒够 ≥5 条或跨 3 来源再评估 ← `知识蒸馏系统搭建手册(1).md` L537 「| 谓词缺口 | 进候选关系池，攒够 ≥5 条或跨 3 来源再评估 |」

### SIG-06 · 字段缺口池 0 项

- 判定：0 项不构成调整需求，写 no_delta 而不是制造提案。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L2`
- 观测（值 + 磁盘定位）：
  - `pools[gap_kind=unregistered_fields].count` = `0` ← `my-agent/02-units/corpus/gaps.json` L9 「"count": 0,」
- 规则依据：
  - `A10` 8.5 字段缺口攒够 ≥5 个对象再转正 ← `知识蒸馏系统搭建手册(1).md` L536 「| 字段缺口 | 进字段候选池，攒够 ≥5 个对象再转正 |」

### SIG-07 · 图示相关字面观测 140 条，但四套体系均无「示例图」类型

- 判定：字面匹配可能含非图示语境；按图示证据资产登记，不新造类型、不造图注与路径。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L3`
- 观测（值 + 磁盘定位）：
  - `pools[gap_kind=figure_field_observations].count` = `140` ← `my-agent/02-units/corpus/gaps.json` L240 「"count": 140,」
  - `derived:figure_observations` = `140` ← 由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。
- 规则依据：
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」

### SIG-08 · 关系记录 621 条，绝大多数仍待 Agent 判读

- 判定：批次大小属机械参数；关系是否成立属 L2，不自动判读。
- 范围限定：本信号只用于机械批次参数观测；621 条关系是否成立属 L2 语义判断，脚本不判读、不建边、不把受控谓词字面命中当成关系成立。
- 调整类 / 风险级：`A_mechanical_auto_adaptable` / `L0`
- 观测（值 + 磁盘定位）：
  - `derived:relation_records` = `621` ← 由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。
  - `derived:controlled_hits` = `584` ← 由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。
  - `derived:uncontrolled_candidates` = `37` ← 由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。
  - `derived:zero_relation_cards` = `5` ← 由 02-units/corpus/units/*.json 全部真实卡逐张重算；校验器再次重算比对。
- 规则依据：
  - `A20` 审阅完成不等于支持成立 ← `知识蒸馏系统搭建手册(1).md` L439 「**规则**：审阅完成 ≠ 支持成立。partial / unsupported / unverifiable 仍须修订或补证。」
  - `A24` 放行顺序：来源→准入→证据→状态→关系结构→回归 ← `知识蒸馏系统搭建手册(1).md` L570 「**放行顺序**：来源 → 准入与建卡 → 证据 → 状态 → 关系与结构 → 回归。」
  - `B06` L2 语义审查由 Agent 决策 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L86 「L2 语义审查：自动收集和整理，Agent 决策」

### SIG-09 · 正式 KU 0 个，未达 20 KU 增量发现门槛

- 判定：0/20，不得触发发现。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L3`
- 观测（值 + 磁盘定位）：
  - `formal_cards_written` = `0` ← `my-agent/02-units/reports/adaptation-stats.json` L28 「"formal_cards_written": 0,」
- 规则依据：
  - `A12` 增量发现攒批门槛 20 KU ← `知识蒸馏系统搭建手册(1).md` L557 「**攒批**：新增/修改 KU 攒够 20 个，Agent 触发一次增量发现（只重推理受影响的节点）。」

### SIG-10 · 第一步与第二步机械校验均为 PASS

- 判定：机械 PASS 不等于语义正确；本信号只用于状态诚实提示，不触发调整。
- 调整类 / 风险级：`C_locked_by_spec_or_user` / `L0`
- 观测（值 + 磁盘定位）：
  - `result` = `PASS` ← `my-agent/01-types/reports/validation.json` L2 「"result": "PASS",」
  - `status` = `PASS` ← `my-agent/02-units/reports/validation.json` L2 「"status": "PASS",」
- 规则依据：
  - `B08` 机械通过不等于知识成立 ← `COPYS(1)/knowledge-distillation-workflow/.agents/guards/state-honesty.md` L23 「- 禁止把“脚本检查通过”解释为知识成立。」
  - `B10` 覆盖检查不能替代 Agent 语义裁决 ← `COPYS(1)/knowledge-distillation-workflow/.agents/guards/apply-gates.md` L14 「6. Agent 已完成语义阅读与类型裁决；机械覆盖检查不能替代该判断。」
  - `A22` 模板跑通不等于语义正确 ← `知识蒸馏系统搭建手册(1).md` L677 「> 以下模板可直接复制给 LLM／Agent。每条都写入了项目的硬约束；不要把「模板跑通」当成「语义正确」。」

### SIG-11 · 真实书第一步：15 类/字段逐字适配，2774 SourceRef PASS，仍是 discovery-only

- 判定：真实章节到位后第一步已重做并 PASS；但 active_system_id 仍 null、语义未裁决，不自动选基线、不建卡。
- 调整类 / 风险级：`C_locked_by_spec_or_user` / `L0`
- 观测（值 + 磁盘定位）：
  - `status` = `ADAPTED_NO_SEMANTIC_DECISION` ← `my-agent/01-types/book-adaptation/registry/book-type-adaptation.json` L3 「"status": "ADAPTED_NO_SEMANTIC_DECISION",」
  - `status` = `PASS` ← `my-agent/01-types/book-adaptation/reports/validation.json` L2 「"status": "PASS",」
  - `stats.refs_ok` = `2774` ← `my-agent/01-types/book-adaptation/reports/validation.json` L6 「"refs_ok": 2774,」
- 规则依据：
  - `A15` 逐段读发现对象（提示词 1） ← `知识蒸馏系统搭建手册(1).md` L615 「2. 逐段读，发现「有名字且有陈述」的对象 → **【提示词 1】**」
  - `A22` 模板跑通不等于语义正确 ← `知识蒸馏系统搭建手册(1).md` L677 「> 以下模板可直接复制给 LLM／Agent。每条都写入了项目的硬约束；不要把「模板跑通」当成「语义正确」。」

### SIG-12 · 真实书第二步：1034 段发现台账（10617 对象/5029 关系候选/649 图注），0 建卡

- 判定：这是发现台账，不是精读结果：类型/角色/准入、关系端点与方向都需 Agent 逐段判读；pending 不是 admit，0 建卡 0 建边 0 语义裁决。
- 调整类 / 风险级：`B_semantic_proposal_only` / `L2`
- 观测（值 + 磁盘定位）：
  - `stats.segments` = `1034` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557506 「"segments": 1034,」
  - `stats.objects` = `10617` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557507 「"objects": 10617,」
  - `stats.relations` = `5029` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557508 「"relations": 5029,」
  - `stats.figures` = `649` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557509 「"figures": 649,」
  - `stats.cards_built` = `0` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557511 「"cards_built": 0,」
  - `stats.semantic_decisions_made` = `0` ← `my-agent/02-units/book-adaptation/registry/book-unit-adaptation.json` L557514 「"semantic_decisions_made": 0」
  - `status` = `PASS` ← `my-agent/02-units/book-adaptation/reports/validation.json` L2 「"status": "PASS",」
- 规则依据：
  - `A15` 逐段读发现对象（提示词 1） ← `知识蒸馏系统搭建手册(1).md` L615 「2. 逐段读，发现「有名字且有陈述」的对象 → **【提示词 1】**」
  - `A16` 分类账三态与 reject 记 mention ← `知识蒸馏系统搭建手册(1).md` L619 「**检查点**：分类账（`04-processing/catalog/`）记录 admit / pending / reject；reject 记 mention。」
  - `A20` 审阅完成不等于支持成立 ← `知识蒸馏系统搭建手册(1).md` L439 「**规则**：审阅完成 ≠ 支持成立。partial / unsupported / unverifiable 仍须修订或补证。」
  - `B10` 覆盖检查不能替代 Agent 语义裁决 ← `COPYS(1)/knowledge-distillation-workflow/.agents/guards/apply-gates.md` L14 「6. Agent 已完成语义阅读与类型裁决；机械覆盖检查不能替代该判断。」

## 口径声明

- `02-units/corpus/` 全部为 selftest 语料回读，`not_a_formal_card = true`，**不计入 8.5 正式门槛统计**。
- 关系记录数是逐张卡重算的第一手统计；`controlled_hits` 只表示谓词字面命中受控表，不表示关系成立。
- 图观测是字面匹配，可能含非图示语境，需 Agent 逐条复核。
