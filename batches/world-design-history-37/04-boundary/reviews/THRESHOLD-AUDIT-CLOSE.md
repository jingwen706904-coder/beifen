# 门槛核算（精读实测）

生成时间：2026-12-08 06:27

> 达到计数只表示「可进入再评估」，**不等于转正、不等于可实施**（手册 L537、副本 evolve-hierarchy L26）。本步 promoted 一律为 0。

| 门槛 | 候选数 | 门槛判定 | 结论 | 转正 |
|---|---:|---|---|---:|
| 新类型 | 220（220 类缺口） | ≥20 攒批 | reassessment_only | 0 |
| 新字段 | 57（57 类缺口） | ≥5 对象 | reassessment_only | 0 |
| 新谓词 | 290 条（287 类缺口，跨 34 章） | ≥5 条或跨 3 来源 | reassessment_only | 0 |
| 20 KU 攒批 | 12537 | 已达数量 | 未触发 | 0 |
| 示例图资产 | 768（有图 733） | — | partially_missing | — |

**20 KU 为什么不触发**：数量已远超 20，但手册 P7 / 副本 evolve-hierarchy 要求纯语义推理、禁止数量阈值自动晋升；本步不因计数自动生成 Topic/Theme/Dimension/Domain。

## 缺口清单（进入池，不删除）

见 `pools/BOUNDARY-POOLS-CLOSE.md`。
