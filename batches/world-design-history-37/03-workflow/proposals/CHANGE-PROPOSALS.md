# 第三步 · 工作流调整提案（B 类：不自动生效）

> 生成时间：2026-12-07 20:31:36。全部提案 `auto_apply_allowed = false`。
> 状态词沿用 wf-router「统一候选边界」，不新造状态。
> **未经 `--mode apply --proposal <id> --approve` 显式授权，任何提案都不得置为 `applied`。**

| 提案 | 情形 | 状态 | 风险 | 门槛达成 | 可授权 | 核心理由 |
|---|---|---|---|---|---|---|
| `P-01` 选定生效基线后锁定类型/字段映射 | 8.5 规则变化 → 同步文档与证据规则 | `blocked` | L2 | 否 | 否 | active_system_id = null；这是用户裁决项，脚本不得代选（A09 不裁决、B12 需用户确认）。 |
| `P-02` 章节到位后按章→节→小节登记与切分（已完成 discovery 层） | 8.5 新来源 → 先登记 → 转写检查 → 阅读提炼 | `candidate` | L2 | 是 | 否 | chapter-inventory.json file_count = 45，真实章节已登记；第一/二步已按章→节→小节生成发现台账（103 |
| `P-03` 类型覆盖差异只入 Other 池，不新增类型 | 8.5 类型/子类新增 → 攒够同类再涌现 | `candidate` | L3 | 否 | 否 | 6 项差异全部来自 selftest 语料；门槛按正式运行统计，当前不计入且不得为单个案例新增。 |
| `P-04` 谓词缺口达标项只进入「再评估」，不自动转正 | 8.5 谓词缺口 → ≥5 条或跨 3 来源再评估 | `needs_evidence` | L3 | 是 | 否 | 2 项达到 ≥5 条（friend_of=6, holder_of=7），但全部来自同一 selftest 语料文件、未经 Agent 语义 |
| `P-05` 字段缺口 0 项：无需调整 | 8.5 字段缺口 → ≥5 个对象再转正 | `no_delta` | L2 | 否 | 否 | 0 项，不构成调整需求；不制造空提案、不固定生成空队列（automation-risk-policy Output contract）。 |
| `P-06` 示例图维持「图示证据资产」登记，不新增类型 | 8.5 类型/子类新增 + 第一步真实观测 | `no_delta` | L3 | 否 | 否 | 四套体系均无「示例图」类型；140 条是字面观测且可能含非图示语境。不得为单张图新增类型。 |
| `P-07` 增量发现保持未触发 | 第九章攒批：新增/修改 KU 攒够 20 个 | `deferred` | L3 | 否 | 否 | 正式 KU 0 个，未达 20 门槛；发现是纯语义推理，不能由脚本触发。 |
| `P-08` 规则同步：把第三步已实现的机械流程写入契约（事实同步，非规则变更） | 8.5 规则变化 → 同步 README / pipeline / quality 及相关证据规则 | `candidate` | L2 | 否 | 否 | 文档同步是事实记录；未经用户确认，不得把本提案或任何 B 类建议记为 implemented。 |
| `P-09` 真实书 discovery 层纳入 8.2 阅读提炼流程，语义精读仍待 Agent | 8.2 切分→逐段读→发现对象；8.5 规则变化同步文档 | `candidate` | L2 | 是 | 否 | 第一/二步已用真实章节跑通 discovery（1034 段/10617 对象候选），工具链稳定；但手册 8.2 的『判新/旧→过闸门→建卡 |
| `P-10` 正式建卡 blocker 由『章节未交付』更新为『基线未选 + 语义裁决未做』 | 8.5 规则变化 → 同步状态描述；先报告后回写 | `candidate` | L2 | 是 | 否 | 真实章节已交付，旧文案『章节未交付』已与事实不符；ingest-status.json 由生成器重跑后已只剩真实阻塞项『基线未选』。语义精读 |

> 当前可授权提案：**0** 条。门槛达成 ≠ 可实施；达标只到「再评估」线的提案仍需 Agent 语义复核与用户裁决。

## 逐条详情

### P-01 · 选定生效基线后锁定类型/字段映射

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`blocked`
- 触发情形：8.5 规则变化 → 同步文档与证据规则
- 门槛：用户显式确认；观测 `null`；要求 `一套体系或用户写明的混合规则`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：候选状态 `blocked` 不允许 apply；8.5 量化门槛未达成；需用户显式确认采纳（B12 / B13）
- 状态理由：active_system_id = null；这是用户裁决项，脚本不得代选（A09 不裁决、B12 需用户确认）。
- 提议变更（**未实施**）：由用户指定 active_system_id（或写明混合规则），随后锁定 02-units 的字段对齐口径并同步契约文档。
- 影响范围：`my-agent/01-types/registry/active-types.json`, `my-agent/02-units/README.md`, `my-agent/contracts/four-step-contract.md`
- 规则依据（真实行号 + 逐字原文）：
  - `A08` 8.5 规则变化 → 同步文档与证据规则 ← `知识蒸馏系统搭建手册(1).md` L534 「| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |」
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」
  - `B12` 用户确认采纳后才升级规则 ← `COPYS(1)/knowledge-distillation-workflow/.agents/skills/08-inspection/system-review/SKILL.md` L40 「6. 用户确认采纳后才路由 `system-upgrade`；本 Skill 不直接写回。」

### P-02 · 章节到位后按章→节→小节登记与切分（已完成 discovery 层）

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`candidate`
- 触发情形：8.5 新来源 → 先登记 → 转写检查 → 阅读提炼
- 门槛：真实章节文件存在；观测 `45 个已登记章节文件`；要求 `≥1 个已登记章节文件`；达成 = `True`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：discovery 层完成不等于语义精读完成：需 Agent 逐段判类型/角色/准入与用户确认基线，脚本不自动建卡
- 状态理由：chapter-inventory.json file_count = 45，真实章节已登记；第一/二步已按章→节→小节生成发现台账（1034 段）。discovery 层已完成，但语义精读与正式建卡仍待基线 + Agent 裁决。
- 提议变更（**未实施**）：保持发现台账；下一步由 Agent 逐段语义精读，登记 source_id / work_id / 独立性组后走正式建卡。
- 影响范围：`my-agent/sources/chapter-inventory.json`, `my-agent/03-workflow/chapters/COVERAGE-LEDGER.md`, `my-agent/03-workflow/chapters/TASK-QUEUE.md`, `my-agent/02-units/book-adaptation/chapters/CHAPTER-DISCOVERY.md`
- 规则依据（真实行号 + 逐字原文）：
  - `A05` 8.3 一次完整流程第 1 步 ← `知识蒸馏系统搭建手册(1).md` L507 「1. 登记来源        02-sources/registry.yml」
  - `A13` 转写检查保留行号与修订依据 ← `知识蒸馏系统搭建手册(1).md` L608 「逐条处置覆盖疑点与收尾疑点：真缺文补、跨栏截断拼合、噪声不补。**保留行号与修订依据**。」
  - `A14` 按章节切分，以行号为定位单位 ← `知识蒸馏系统搭建手册(1).md` L614 「1. 按章节切分 `full.md`，以行号为定位单位；」
  - `A15` 逐段读发现对象（提示词 1） ← `知识蒸馏系统搭建手册(1).md` L615 「2. 逐段读，发现「有名字且有陈述」的对象 → **【提示词 1】**」

### P-03 · 类型覆盖差异只入 Other 池，不新增类型

- 调整类：`B_semantic_proposal_only`；风险级：`L3`；状态：`candidate`
- 触发情形：8.5 类型/子类新增 → 攒够同类再涌现
- 门槛：攒够同类再涌现；不得为单个案例新增；观测 `6 项（selftest，不计正式统计）`；要求 `正式运行中同类对象攒够后由 Agent 判定同类性`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：8.5 量化门槛未达成；需用户显式确认采纳（B12 / B13）
- 状态理由：6 项差异全部来自 selftest 语料；门槛按正式运行统计，当前不计入且不得为单个案例新增。
- 提议变更（**未实施**）：保留四套并列体系，不合并、不补英文 id；差异交第四步边界审查，由用户裁决。
- 影响范围：`my-agent/01-types/registry/（四套并列，本步不修改）`, `my-agent/04-boundary/`
- 规则依据（真实行号 + 逐字原文）：
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」
  - `B07` L3 结构/建模变化不自动 apply ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L87 「L3 冲突、建模和结构变化：专项审查，不自动 apply」

### P-04 · 谓词缺口达标项只进入「再评估」，不自动转正

- 调整类：`B_semantic_proposal_only`；风险级：`L3`；状态：`needs_evidence`
- 触发情形：8.5 谓词缺口 → ≥5 条或跨 3 来源再评估
- 门槛：≥5 条或跨 3 来源再评估；观测 `18 项，达标 2 项，跨来源数 1`；要求 `达标后由 Agent 逐条语义复核 + 用户裁决`；达成 = `True`
- 达成含义：仅表示达到「再评估」条件，不表示谓词可转正或提案可实施
- 可授权：`False`；阻断项：达标只到「再评估」线；未经 Agent 逐条语义复核与用户裁决，不得实施
- 状态理由：2 项达到 ≥5 条（friend_of=6, holder_of=7），但全部来自同一 selftest 语料文件、未经 Agent 语义复核；「再评估」≠ 转正，且不得自动建边。
- 提议变更（**未实施**）：把达标谓词列为待复核清单，交第四步；不写回 relation-types.yml、不自动建关系。
- 影响范围：`COPYS(1)/knowledge-distillation-workflow/.agents/skills/01-intake/ingest/references/relation-types.yml（只读，不修改）`, `my-agent/04-boundary/`
- 规则依据（真实行号 + 逐字原文）：
  - `A11` 8.5 谓词缺口攒够 ≥5 条或跨 3 来源再评估 ← `知识蒸馏系统搭建手册(1).md` L537 「| 谓词缺口 | 进候选关系池，攒够 ≥5 条或跨 3 来源再评估 |」
  - `A20` 审阅完成不等于支持成立 ← `知识蒸馏系统搭建手册(1).md` L439 「**规则**：审阅完成 ≠ 支持成立。partial / unsupported / unverifiable 仍须修订或补证。」
  - `B06` L2 语义审查由 Agent 决策 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L86 「L2 语义审查：自动收集和整理，Agent 决策」

### P-05 · 字段缺口 0 项：无需调整

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`no_delta`
- 触发情形：8.5 字段缺口 → ≥5 个对象再转正
- 门槛：攒够 ≥5 个对象再转正；观测 `0 项`；要求 `≥5 个对象`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：候选状态 `no_delta` 不允许 apply；8.5 量化门槛未达成
- 状态理由：0 项，不构成调整需求；不制造空提案、不固定生成空队列（automation-risk-policy Output contract）。
- 提议变更（**未实施**）：保持现状。
- 影响范围：无
- 规则依据（真实行号 + 逐字原文）：
  - `A10` 8.5 字段缺口攒够 ≥5 个对象再转正 ← `知识蒸馏系统搭建手册(1).md` L536 「| 字段缺口 | 进字段候选池，攒够 ≥5 个对象再转正 |」

### P-06 · 示例图维持「图示证据资产」登记，不新增类型

- 调整类：`B_semantic_proposal_only`；风险级：`L3`；状态：`no_delta`
- 触发情形：8.5 类型/子类新增 + 第一步真实观测
- 门槛：不得为单个案例新增；反复出现结构性需求再入池；观测 `140 条字面观测（未逐条语义复核）`；要求 `正式精读中出现可复现的结构性需求`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：候选状态 `no_delta` 不允许 apply；8.5 量化门槛未达成
- 状态理由：四套体系均无「示例图」类型；140 条是字面观测且可能含非图示语境。不得为单张图新增类型。
- 提议变更（**未实施**）：维持 `figure.registration = evidence_asset_not_new_type`；若章节精读反复出现无法表达的情形，记入第四步缺口池。
- 影响范围：`my-agent/03-workflow/config/workflow-baseline.json 的 figure.registration（本步不修改）`, `my-agent/04-boundary/`
- 规则依据（真实行号 + 逐字原文）：
  - `A09` 8.5 类型新增须攒够同类，不得为单个案例新增 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」
  - `B07` L3 结构/建模变化不自动 apply ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L87 「L3 冲突、建模和结构变化：专项审查，不自动 apply」

### P-07 · 增量发现保持未触发

- 调整类：`B_semantic_proposal_only`；风险级：`L3`；状态：`deferred`
- 触发情形：第九章攒批：新增/修改 KU 攒够 20 个
- 门槛：攒够 20 个新 KU 触发一次增量发现；观测 `0/20`；要求 `20`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：候选状态 `deferred` 不允许 apply；8.5 量化门槛未达成
- 状态理由：正式 KU 0 个，未达 20 门槛；发现是纯语义推理，不能由脚本触发。
- 提议变更（**未实施**）：保持未触发；正式建卡后按计数重新观测。
- 影响范围：`N11`
- 规则依据（真实行号 + 逐字原文）：
  - `A12` 增量发现攒批门槛 20 KU ← `知识蒸馏系统搭建手册(1).md` L557 「**攒批**：新增/修改 KU 攒够 20 个，Agent 触发一次增量发现（只重推理受影响的节点）。」
  - `B07` L3 结构/建模变化不自动 apply ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L87 「L3 冲突、建模和结构变化：专项审查，不自动 apply」

### P-08 · 规则同步：把第三步已实现的机械流程写入契约（事实同步，非规则变更）

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`candidate`
- 触发情形：8.5 规则变化 → 同步 README / pipeline / quality 及相关证据规则
- 门槛：用户确认采纳后才升级规则；观测 `本次交付已同步文档，未改动任何既有语义规则`；要求 `用户显式确认`；达成 = `False`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：8.5 量化门槛未达成；需用户显式确认采纳（B12 / B13）
- 状态理由：文档同步是事实记录；未经用户确认，不得把本提案或任何 B 类建议记为 implemented。
- 提议变更（**未实施**）：更新 README / 四步契约 / SKILL 中的第三步状态描述；不改类型、字段、谓词、准入规则。
- 影响范围：`my-agent/README.md`, `my-agent/contracts/four-step-contract.md`, `my-agent/skills/03-adapt-workflow/SKILL.md`
- 规则依据（真实行号 + 逐字原文）：
  - `A08` 8.5 规则变化 → 同步文档与证据规则 ← `知识蒸馏系统搭建手册(1).md` L534 「| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |」
  - `A06` 规则/代码变更后必须重建与回归 ← `知识蒸馏系统搭建手册(1).md` L518 「### 8.4 修改后必做」
  - `B13` 未确认的建议不得记为已实施 ← `COPYS(1)/knowledge-distillation-workflow/.agents/skills/08-inspection/system-review/SKILL.md` L73 「无 findings 是合法结果，但必须说明已审查范围。未经确认不得把建议记为 implemented，也不得自动修改规则、知识或运行状态。」
  - `B14` 零候选不得标为 applied ← `COPYS(1)/knowledge-distillation-workflow/.agents/skills/07-output/retrospect/SKILL.md` L50 「- 不把零候选输出标为 `applied` 或旧值 `filed_back`。」

### P-09 · 真实书 discovery 层纳入 8.2 阅读提炼流程，语义精读仍待 Agent

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`candidate`
- 触发情形：8.2 切分→逐段读→发现对象；8.5 规则变化同步文档
- 门槛：真实章节 discovery 已跑通且校验 PASS；观测 `1034 段、34040 SourceRef PASS、0 建卡`；要求 `Agent 逐段语义精读 + 用户确认基线后走正式建卡`；达成 = `True`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：真实书 discovery 是事实记录；语义精读、基线选定与状态回写均需 Agent + 用户显式确认，B 类不自动生效
- 状态理由：第一/二步已用真实章节跑通 discovery（1034 段/10617 对象候选），工具链稳定；但手册 8.2 的『判新/旧→过闸门→建卡』属语义任务，脚本不做，不能把发现台账当成已精读。
- 提议变更（**未实施**）：在契约/SKILL 记录 discovery 已完成、语义精读待办；不修改任何类型/字段/准入规则。
- 影响范围：`my-agent/contracts/four-step-contract.md`, `my-agent/skills/02-adapt-units/SKILL.md`, `my-agent/02-units/book-adaptation/README.md`
- 规则依据（真实行号 + 逐字原文）：
  - `A04` 8.2 阅读提炼连续过程 ← `知识蒸馏系统搭建手册(1).md` L492 「切分（书籍结构）→ 逐段读 → 发现对象」
  - `A15` 逐段读发现对象（提示词 1） ← `知识蒸馏系统搭建手册(1).md` L615 「2. 逐段读，发现「有名字且有陈述」的对象 → **【提示词 1】**」
  - `A06` 规则/代码变更后必须重建与回归 ← `知识蒸馏系统搭建手册(1).md` L518 「### 8.4 修改后必做」
  - `A08` 8.5 规则变化 → 同步文档与证据规则 ← `知识蒸馏系统搭建手册(1).md` L534 「| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |」

### P-10 · 正式建卡 blocker 由『章节未交付』更新为『基线未选 + 语义裁决未做』

- 调整类：`B_semantic_proposal_only`；风险级：`L2`；状态：`candidate`
- 触发情形：8.5 规则变化 → 同步状态描述；先报告后回写
- 门槛：状态诚实：blockers 须与磁盘真实状态一致；观测 `file_count=45，cards_written=0，active_system_id=null`；要求 `用户确认同步文案 + 选定基线`；达成 = `True`
- 达成含义：表示达到该情形的量化门槛；仍不替代语义复核与用户授权
- 可授权：`False`；阻断项：真实书 discovery 是事实记录；语义精读、基线选定与状态回写均需 Agent + 用户显式确认，B 类不自动生效
- 状态理由：真实章节已交付，旧文案『章节未交付』已与事实不符；ingest-status.json 由生成器重跑后已只剩真实阻塞项『基线未选』。语义精读未做体现在 book-adaptation 的 discovery-only 状态。此处只提案同步状态描述，不自行改 active_system_id、不建卡。
- 提议变更（**未实施**）：更新 ingest-status.json / 契约 / SKILL 中 blocker 表述；不改任何语义规则、不回写派生状态。
- 影响范围：`my-agent/02-units/reports/ingest-status.json`, `my-agent/contracts/four-step-contract.md`, `my-agent/skills/03-adapt-workflow/SKILL.md`
- 规则依据（真实行号 + 逐字原文）：
  - `A17` 状态派生先报告，不回写 ← `知识蒸馏系统搭建手册(1).md` L638 「python 05-scripts/status.py            # 先报告，不回写」
  - `A18` 用户授权后才回写 ← `知识蒸馏系统搭建手册(1).md` L639 「python 05-scripts/status.py --fix      # 用户授权后回写」
  - `B10` 覆盖检查不能替代 Agent 语义裁决 ← `COPYS(1)/knowledge-distillation-workflow/.agents/guards/apply-gates.md` L14 「6. Agent 已完成语义阅读与类型裁决；机械覆盖检查不能替代该判断。」
  - `A08` 8.5 规则变化 → 同步文档与证据规则 ← `知识蒸馏系统搭建手册(1).md` L534 「| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |」

## 门禁

1. 机械参数调整属 L0，见 `reports/mechanical-adaptations.json`；语义/规则调整属 L2/L3，只进本提案。
2. 门槛未达、状态为 `blocked` / `deferred` / `no_delta` 的提案，即使带 `--approve` 也会被拒绝。
3. 授权记录写入 `proposals/approvals.json`，生成新版本快照（不覆盖 v0.1），并写 `versions/CHANGELOG.md`。
4. 引擎无法分辨 CLI 调用者身份，只能记录「显式授权标志」；这不是身份凭证。
