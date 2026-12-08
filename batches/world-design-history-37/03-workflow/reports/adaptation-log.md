# 第三步 · 工作流调整记录

> 生成时间：2026-12-07 20:31:36。本文件据实记录**已发生**的调整，不把建议写成已实施。

## 1. A 类：机械参数适配（L0，允许自动，但留痕可回滚）

- 本次自动生效条目：**1** 条。

### `segmentation.heading_levels` — `ADAPTED`

- 自动生效：`True`；before = `[1, 2, 3]`；after = `[1, 2]`；回滚值 = `[1, 2, 3]`
- 理由：按真实章节标题层级分布适配；只改机械切分参数，不改任何类型/字段/谓词语义。
- 证据条数：4；规则依据：`A14` L614, `B04` L84, `B10` L14

### `batch.relation_review_size` — `NOT_STATED_IN_SOURCE`

- 自动生效：`False`；before = `None`；after = `None`；回滚值 = `None`
- 理由：规范未给出批次大小；保持 null，不编造数值。章节到位后可按真实小节数机械计算建议值，仍不触碰语义。
- 证据条数：0；规则依据：`A01` L33, `B09` L38

- 算法 dry-run（非章节语料）：`知识元分析/PNP-KU/examples.md`，共 188 个标题、层级 {'1': 1, '2': 46, '3': 141}、188 个切分段。该语料标题层级与引擎默认值一致，算法判定 NO_CHANGE；验证的是「探测 + 判定」能运行，不是章节适配结果。

## 2. B 类：语义 / 规则调整提案（L2/L3，不自动生效）

| 提案 | 状态 | 门槛达成 | 是否实施 |
|---|---|---|---|
| `P-01` 选定生效基线后锁定类型/字段映射 | `blocked` | 否 | 否（applied_at = null） |
| `P-02` 章节到位后按章→节→小节登记与切分（已完成 discovery 层） | `candidate` | 是 | 否（applied_at = null） |
| `P-03` 类型覆盖差异只入 Other 池，不新增类型 | `candidate` | 否 | 否（applied_at = null） |
| `P-04` 谓词缺口达标项只进入「再评估」，不自动转正 | `needs_evidence` | 是 | 否（applied_at = null） |
| `P-05` 字段缺口 0 项：无需调整 | `no_delta` | 否 | 否（applied_at = null） |
| `P-06` 示例图维持「图示证据资产」登记，不新增类型 | `no_delta` | 否 | 否（applied_at = null） |
| `P-07` 增量发现保持未触发 | `deferred` | 否 | 否（applied_at = null） |
| `P-08` 规则同步：把第三步已实现的机械流程写入契约（事实同步，非规则变更） | `candidate` | 否 | 否（applied_at = null） |
| `P-09` 真实书 discovery 层纳入 8.2 阅读提炼流程，语义精读仍待 Agent | `candidate` | 是 | 否（applied_at = null） |
| `P-10` 正式建卡 blocker 由『章节未交付』更新为『基线未选 + 语义裁决未做』 | `candidate` | 是 | 否（applied_at = null） |

本期 **0 条 B 类提案被实施**；当前可授权 **0** 条。任何规则变化都需用户显式授权（A17/A18/B12/B13），且门槛达成只到「再评估」线，不等于转正。

## 3. 修改后必做（A06）

本轮未改动 01-types / 02-units 的任何规则或数据，因此不触发注册表重跑；如后续有 B 类提案获授权并改动类型注册表，必须回到第一步重跑 `adapt_types.py` + `validate_types.py`，再跑 `validate_units.py` 与 `validate_workflow.py`。
