---
name: 04-boundary-review
kind: leaf
version: 0.1.0
stage: 4-of-4
triggers:
  - 边界审查
  - 类型边界
  - 知识发现
  - 知识图谱
  - adapt-boundary
description: >
  第四步：知识元类型的边界审查与发现。以真实批次、前三步缺口池与 B 类提案为输入，
  做类型覆盖审查、P4 相邻类型观察、8.5 门槛核算、五层发现触发状态、知识图谱就绪状态
  与章→节→小节覆盖台账；脚本只做机械，语义裁决留 Agent 与用户。
---

# 04-boundary-review · 边界审查与发现

## 1. 权威输入（只读，不改写）

- 手册：`知识蒸馏系统搭建手册(1).md` 的 P4(L48) / P7(L51) / P8(L52)、
  8.5 门槛(L535–539)、五层(L547–551)、网状/生命周期/攒批(L553–557)、
  章节切分(L614–615)、纯语义推理(L817–819)、审阅规则(L439)、分类账(L499/L619)、图谱(L114/L184/L523/L652)。
- 副本：`evolve-hierarchy/SKILL.md`、`build-hierarchy/SKILL.md`、`system-review/SKILL.md`、
  `state-honesty.md`、`apply-gates.md`、`knowledge-graph/SKILL.md`。
- 前三步：`01-types/registry/kds-15.json` 与 `active-types.json`、
  `02-units/corpus/gaps.json`、`03-workflow/proposals/CHANGE-PROPOSALS.json`、
  `03-workflow/config/workflow-baseline.json`（U1–U5）。
- **真实批次**（本步的主要审查输入）：`02-units/batches/ArtDeco-KU/` 的
  `batch.json` / `catalog.jsonl` / `decisions.json` / `relation-candidates.jsonl` /
  `units/_index.json` / `registry.yml` / `gaps.md`；
  `03-workflow/实源工作流/` 的 `配置.json` / `manifest.json` / `sections.jsonl` /
  `figures.jsonl` / `status.json` / `待复核.md` / `复读记录.json` / `调整记录.json`。

规则锚定登记在 `04-boundary/config/boundary-rules.json`（42 条），
**运行时按 needle 实时解析行号 + 逐字原文 + sha256，不唯一即终止**。

## 2. 六类机械动作

| # | 动作 | 产出 |
|---|---|---|
| 1 | 类型覆盖：注册 15 类 vs 实际 11 类，未用 4 类、`id=null` 但被使用的 4 类 | `reviews/TYPE-BOUNDARY-REVIEW.md` |
| 2 | P4 判定问：注册表 `admission_test` ↔ 批次 `type_test` 逐字对照；相邻类型对陈列 | 同上 |
| 3 | 门槛核算：新类型 / 字段 / 谓词 / 20 KU / 图示资产 + B 类提案准入 | `reviews/THRESHOLD-AUDIT.md` |
| 4 | 缺口池生命周期：进池、不删除、可复活、`superseded` 替代 | `pools/BOUNDARY-POOLS.md` |
| 5 | 五层发现触发状态 + 知识图谱就绪状态 | `discovery/DISCOVERY-STATE.md` |
| 6 | 章→节→小节覆盖台账（章节缺失即 `NO_INPUT`） | `chapters/CHAPTER-COVERAGE.md` |

另有 `reports/CLOSURE.md`（闭环）与 `reports/validation.md`（机械校验）。

## 3. 铁律

1. **不裁决语义**：不写 P4 单一区分判定问（`single_discriminating_question = null`）、
   不判相邻类型是否成立、不判准入、不判关系方向、不判层级归属。
2. **不晋升**：`promoted_count = 0`；新类型 / 字段 / 谓词 / 结构节点全为 0。
3. **门槛 ≠ 转正**：命中手册 L537 只记 `reassessment_only`；
   副本 `evolve-hierarchy` L26 禁止数量阈值自动晋升。
4. **语料不混算**：第二步 `examples.md` selftest 缺口与真实批次独立性组不同，
   只入池留痕、`counted_toward_threshold = false`。
5. **提案不越级**：第三步 B 类提案未经授权不得进入本步裁决。
6. **图谱不造**：`NOT_READY` 时不生成节点、边、HTML；缺层级 KU 显示「待组织」，
   不为布局推断归属（knowledge-graph L66）。
7. **章节不预填**：《世界设计史》`book_root=null` / `file_count=0` → 该侧台账 0 行；
   `ADBook-KU` 的真实中文目录 `ADB03.md` 生成 85 行结构台账（68 个最细小节），
   三类提取列初值「未提取」；不把论文逐段台账或他书目录冒充设计史章节精读结果。
8. **闭环不自动**：只有用户显式裁决且改动注册表，才回第一步重跑；否则 `close-loop` = `DENIED`。
9. **状态诚实**：`pending` 不是 `admit`；机械 PASS 不是语义成立；不把建议记为 `implemented`。

## 4. 逐章逐小节精读接入（用户硬约束 U1–U5）

章节到位后：

1. `03-workflow/实源工作流/配置.json` 设 `book_root`；
2. 目录结构 `BOOK_ROOT/*_解析结果/第N章/full.md`，原本对照 `BOOK_ROOT/*_章节切分/*.pdf`
   （依据 `实源工作流/workflow.py` L186–193 真实实现）；
3. `python -X utf8 adapt_boundary.py --mode chapters` → 每个最细小节一行；
4. Agent 逐小节精读，登记**知识元 / 知识关系 / 示例图**三类，各带来源定位；
5. 全书同粒度，逐行核对不漏节；「第 2 章 美索不达米亚」这类例子下每个小节都要处理，不抽样；
6. 示例图按**图示证据资产**登记，不新增类型、不造图、不造路径、不造图注。

## 5. 命令与完成判据

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/04-boundary/scripts"
python -X utf8 adapt_boundary.py --mode anchors
python -X utf8 adapt_boundary.py
python -X utf8 validate_boundary.py              # 必须 PASS
```

判据：42 锚定唯一命中；每条 SourceRef 可回磁盘复现且 sha256 一致；
门槛计数可从磁盘重算；`promoted = 0`、`deleted = 0`、`triggered = false`、
图谱 `NOT_READY`；《世界设计史》台账 0 行、`ADBook-KU` 目录台账行数与真实目录条目一致；
无占位符、无 Python 值直出。

**当前回归**：42 锚定 / 440 条 SourceRef / 8 行门槛 / 32 条缺口池 /
5 组相邻类型对 / 85 行真实逐小节台账，`PASS`、0 错误。

## 6. 下一跳

第四步是四步的**终点也是回环点**：用户裁决若改动类型注册表 →
回第一步 `adapt_types.py` + `validate_types.py`，再重跑第二/三/四步校验。
正式关系与结构层级就绪后，才按手册 L523 重建图谱。
本 Skill 不直接写回类型注册表、知识卡或工作流规则。
