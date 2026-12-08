# 第三步 · 工作流适配机械校验

- 结果：**PASS**
- 时间：2026-12-07 20:35:32
- 错误：0；警告：0

## 检查统计

| 项目 | 数量 |
|---|---:|
| `anchor_warnings` | 0 |
| `anchors_rechecked` | 38 |
| `coverage_rows_checked` | 1071 |
| `derived_metrics_rechecked` | 6 |
| `mechanical_records_checked` | 2 |
| `observations_rechecked` | 31 |
| `proposals_checked` | 10 |
| `refs_checked` | 1225 |
| `signals_checked` | 12 |
| `thresholds_rechecked` | 3 |

## 错误

- 无。

## 警告

- 无。

## 未校验（留给 Agent / 用户，不以 PASS 冒充）

1. 提案本身是否合理、8.5 情形归纳是否恰当 —— 属 L2/L3 语义判断。
2. 621 条关系是否成立、方向是否正确；140 条图观测是否真为示例图。
3. 生效基线该选哪套体系；章节到位后逐小节提取结果是否正确。
4. `applied` 授权的真实性：引擎只记录 CLI 显式标志，不校验调用者身份。

依据：state-honesty「禁止把脚本检查通过解释为知识成立」；apply-gates「机械覆盖检查不能替代该判断」。
