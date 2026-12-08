# 第四步 · 知识发现状态

> 生成：2026-12-07 20:31:41　·　**触发 = `false`**；新建节点 Topic 0 / Theme 0 / Dimension 0 / Domain 0。

## 五层成立门槛（全部摘自手册 L547–551）

| 层 | 名称 | 成立门槛（原文） | 出处 |
|---:|---|---|---|
| 1 | Domain | | **Domain** | 多个 Dimension 围绕的总问题域 | 多个 Dimension 围绕 | | `知识蒸馏系统搭建手册(1).md` L551 |
| 2 | Dimension | | **Dimension** | 多个 Theme 共享的分析轴 | 多个 Theme 共享 | | `知识蒸馏系统搭建手册(1).md` L550 |
| 3 | Theme | | **Theme** | 多个 Topic 反复共现的稳定问题群 | 多个 Topic 共现 | | `知识蒸馏系统搭建手册(1).md` L549 |
| 4 | Topic | | **Topic** | 一组 KU 围绕一个可研究问题 | ≥2 个 KU 且能说清问题 | | `知识蒸馏系统搭建手册(1).md` L548 |
| 5 | KU | | **KU** | 知识元（15 类） | 过准入 | | `知识蒸馏系统搭建手册(1).md` L547 |

## 计数观察 vs 实际触发

- 真实批次过准入 KU = 56；索引内 KU = 56；数值门槛 20，计数达到 = `true`。
- 但 `triggered = false`。计数达到只是可观测量；手册 P7 / L817 要求纯语义推理，副本 evolve-hierarchy L26、L32 明确不得由数量阈值自动晋升、脚本不得自动决定 placement。是否触发一次增量发现由 Agent 判定。

## 为什么没有生成结构

- 手册 P7 / L817：知识发现靠纯语义推理，不用聚类算法；本步不生成任何 Topic/Theme/Dimension/Domain 节点。
- 手册 L553 / L818 / L819：多对多网状、不写死层级、不预设；失去支撑进休眠池，不删除。
- 副本 evolve-hierarchy L26 / L32：不得由数量阈值自动晋升；脚本不得自动决定 placement。
- 副本 build-hierarchy L13：层级是可演化的解释结构，不是自动分类结果。
- 副本 system-review L40 / L73：用户确认采纳后才路由升级；未经确认不得记为 implemented。

## 层间隔离

结构节点（domain/dimension/theme/topic）、claim、废弃类型不混入知识元类型；副本 build-hierarchy L24 规定 cluster 只作发现候选、不是结构节点。
第一步注册表里结构节点 0 条、废弃类型 0 条，均不混作知识元类型。

## 知识图谱就绪状态

**`NOT_READY`**。图谱是派生层：必须先有正式 relations.json 与已裁决的结构层级。本批 11 条关系仍是候选（pending），结构节点 0 个，KU 没有 Topic membership。此时渲染图谱只会造边、造节点或为布局推断归属。

| 观测项 | 值 |
|---|---|
| `ku_cards` | 56 |
| `relation_candidates` | 11 |
| `relation_candidates_pending` | 11 |
| `formal_relations` | 0 |
| `structure_nodes` | 0 |
| `ku_with_topic_membership` | 0 |

硬规则：

- 手册 L184：_relation_reviews.jsonl 门禁通过后才导出 relations.json / graph.html。
- 手册 L114：graph.json / graph.html 是派生数据，不是权威数据。
- 手册 L652：索引、图谱、结构索引与数据必须一致。
- 副本 knowledge-graph L66：缺失 Theme 或 Topic membership 的 KU 必须显示为待组织状态，不得为布局效果推断正式归属。
- 副本 knowledge-graph L30：图谱数据来自 KU + 正式层级 + 权威 relation index。

- 将来：正式关系通过门禁、且结构层级经 Agent 语义裁决与用户确认后，按手册 L523 的 graph.py 重建；随后按 L652 检查索引、图谱、结构索引一致。
- 本步不生成任何图谱节点、边或 HTML，也不推断 KU 的层级归属。

## 未校验

本步不判研究问题、不判 KU 归属、不判共现稳定性；这些是 Agent 的语义工作。
