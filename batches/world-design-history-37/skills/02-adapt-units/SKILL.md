---
name: adapt-ku-units
description: 第二步技能：把真实来源文本中的具体对象自动适配成四层结构化知识元候选卡，逐字段带行号溯源，并生成分类账与缺口池。
trigger:
  - 用户要求「适配具体知识元」「自动化建卡」「提取知识元/关系/示例图」
  - 第三步章节文本已交付并登记后，按章/节/小节批量适配
  - 需要回归验证具体知识元适配引擎（selftest 语料回读）
stage: 2
status: implemented
next_hop: adapt-workflow（第三步，引擎已实现并 PASS；章节精读待接入）；边界缺口交 04-boundary
---

# adapt-ku-units · 具体知识元自动化适配

## 1. 这个技能做什么

把**已登记的、磁盘上真实存在的来源文本**切成具体对象片段，再逐行登记成四层结构化候选卡：

```
真实来源（只读） → segment_examples / segment_chapters → adapt_segment()
                 → corpus/ 或 units/ 下的 UnitCard
                 → ledger.json / gaps.json / FIELD-OBSERVATIONS.md
                 → validate_units.py → reports/validation.*
```

它适配的是**一个个具体对象**（有名字、有实质陈述、有来源定位），不是类型定义。
脚本只做机械登记；类型判定、准入四问、关系方向由 Agent 裁决（手册 L202、L693–715）。

## 2. 输入

| 输入 | 文件 | 要求 |
|---|---|---|
| 来源登记 | `02-units/source-manifest.json` | 只登记真实存在的路径；缺失即终止 |
| 类型与字段权威 | `01-types/registry/<system_id>.json`（四套并列） | 只做精确字符串比对，不合并、不裁决 |
| 生效基线 | `01-types/registry/active-types.json` | `null` 时禁止 `ingest` 正式建卡 |
| 受控谓词 | `COPYS(1)/.../relation-types.yml` | 67 个 type + 6 个 legacy，只读比对 |
| 卡结构契约 | `02-units/unit-card.schema.json` | 四层 / 两种模式 / 硬规则 |

新增来源：在 `source-manifest.json` 加一条 `source_id + path + role + segmenter`，
重跑即可。章节切分器 `segment_chapters()` 按 `#/##/###` 生成 `heading_path`。
真实《世界设计史》已交付，另走 `02-units/book-adaptation/` 发现链路（见下），
`segment_chapters()` 仍未被该链路使用（它面向结构化 `examples.md`，真实书是叙述体）。

## 3. 执行

```bash
cd 02-units/scripts
python -X utf8 adapt_units.py                 # selftest：真实语料回读（默认）
python -X utf8 validate_units.py              # 必须 PASS
python -X utf8 adapt_units.py --mode ingest   # 正式入口；当前 NO_INPUT 空转
# 章节交付且基线确认后：
# python -X utf8 adapt_units.py --mode ingest --system <id> --source <已登记路径>
```

## 4. 输出

| 文件 | 内容 |
|---|---|
| `corpus/units/*.json` | 18 张 selftest 候选卡（四层 + 字段对齐 + 分类账条目） |
| `corpus/ledger.json` | `admit/pending/reject` 分类账；selftest 全为 `pending` |
| `corpus/gaps.json` | 未登记字段 / 未映射类型 / 谓词缺口 / 图观测，全部 `in_pool` |
| `corpus/UNIT-INDEX.md` | 真实对象名 + 行区间 + 每层计数索引 |
| `corpus/FIELD-OBSERVATIONS.md` | 字段、类型、谓词、示例图对齐观察（人读） |
| `reports/validation.*` | 逐条引文复现、sha256、占位符、状态诚实、端点校验 |
| `reports/ingest-status.json` | 正式入口的空转状态与 blocker |
| `units/` | 正式卡库；**当前为空** |

## 5. 硬约束（违反即停止）

1. 源文件不存在 → 失败，不猜内容；每个值带 `path + line + quote`，可回磁盘逐字复现。
2. `selftest` 产出必须 `not_a_formal_card = true`，不得写入 `units/`。
3. `active_system_id = null` 且未显式 `--system` → `ingest` 返回 `NO_INPUT`，不建卡。
4. 脚本不判类型、不判准入、不判关系方向；`my_agent_decision` 恒为 `pending`。
5. 关系记录恒为 `pending_agent_review`；端点只记原文链接，`target_local_asset = false`，
   不为连关系造端点（手册 L714、L862）。
6. 不写 `confirmed` / `externally_verified`；不伪造本地路径；不造图、不造路径、不新增类型。
7. 缺口只入池、不删除、不自动晋升；门槛摘自手册 L535–537。
8. 中文标签只观察不映射；嵌套短键的登记路径是**后缀同现候选**，不写回卡字段。
9. 机械 PASS ≠ 语义正确；校验器明确列出四项「未校验」。

## 6. 完成判据

- `validate_units.py` 返回 `PASS`（0 错误）；
- 6172 条 SourceRef 全部可复现、sha256 一致；
- `ledger.json` 中 `admit = 0`、`pending = 卡数`；所有缺口 `in_pool`；
- `units/` 为空；`ingest` 状态如实记录基线未选与 Agent 语义裁决未做；
- 真实书发现链路 `validate_book_units.py` 返回 `PASS`（34040 SourceRef、15 锚定、0 错误）；
- 没有改动知识库里任何原始文件；`book-adaptation` 只产出发现候选，仍未生成正式知识元卡。

## 7. 下一跳

- **真实书发现已完成**：`02-units/book-adaptation/` 基于真实章节做 1034 段发现台账
  （10617 对象候选 / 5029 关系候选 / 649 图注候选），只发现不建卡。下一步需 Agent 逐段精读、
  按手册 4.1–4.5 判类型/角色/准入、按 7.1–7.3 判关系端点与方向，才能在基线确认后正式建卡。
- **第三步**：用户确认基线后，用 `--mode ingest` 走同一适配器，
  按章 → 节 → 小节逐层精读，每小节登记知识元 / 知识关系 / 示例图，产出逐小节覆盖台账；
  示例图按**图示证据资产**处理，不新造类型（见 `contracts/four-step-contract.md` 第 3 节）。
- **第四步**：`04-boundary-review` **已实现并 PASS**；`corpus/gaps.json` 与正式缺口池、
  真实批次 `ArtDeco-KU` 一起进边界审查，当前 0 晋升、32 条缺口全 `in_pool`。
  裁决若改动类型注册表，回到第一步重跑 `adapt_types.py` + `validate_types.py`。
