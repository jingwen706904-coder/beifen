# 第二步（基于真实《世界设计史》）· 具体知识元自动化适配

> 状态 **DISCOVERY_ONLY_NO_CARDS**　·　全局基线 `active_system_id = null`（脚本不替用户选）

## 1. 这一步做了什么

按手册提示词1（运行时逐字锚定）**只做发现**：逐章逐小节列出「有名字且有陈述」的对象，每个对象记录**名称、行号、来源对它的陈述原文**。

- 不建卡、不判类型、不判角色、不判准入、不判关系方向、不选基线（手册：`只做发现，不建卡、不判类型、不判角色。`）。
- 关系只登记**原文线索行**，subject/predicate/object/方向一律 `null`，不建边（手册 7.3：正式边须显式判读放行）。
- 示例图只做图注 + 图片引用 + 本地图片是否存在的观测，归属到所在最细阅读段，不建图卡、不建图谱。

## 2. 真实输入

- 45 个章节 `full.md`（来自 `Desktop/世界设计史/`，由 `sources/chapter-inventory.json` 登记），不扫描知识库内部冒充。
- 规则来源：《知识蒸馏系统搭建手册(1).md》 + 真实 `relation-types.yml`（受控谓词 67 条）。
- 所有路径、sha256、行号在运行时从磁盘读取；文件缺失即终止。

## 3. 产出

| 文件 | 内容 |
|---|---|
| `registry/book-unit-adaptation.json` | 全量：段、对象候选、关系候选、图注候选、覆盖台账、规则锚定 |
| `registry/BOOK-UNIT-INDEX.md` | 人可读索引 + 规则锚定表 + 前 30 条对象候选 |
| `registry/source-manifest.json` | 真实来源登记（章节数、规则文件 sha256） |
| `chapters/CHAPTER-DISCOVERY.json` / `.md` | **逐章逐小节发现台账**（1034 行，三类候选计数 + 行号） |
| `reports/validation.json` / `.md` | 机械校验报告 |

规模：1034 个最细阅读段、10617 条对象候选、5029 条关系候选、649 条示例图候选。

## 4. 逐字溯源

每条候选都带 `path + sha256 + line + quote`，`validate_book_units.py` 逐条回磁盘复现。

- 对象：`name_literal`（逐字原文锚点）+ `name_head`（机械左侧功能词截断，仍是原文子串，需 Agent 确认名称边界）+ `statement_source_ref`（来源陈述原文）。
- 关系：`cue_literals`（原文线索词）+ `statement_source_ref`（原文行）；谓词不填。
- 图注：`caption_source_ref` + 图片引用 + 本地是否存在。

## 5. 校验

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/02-units/book-adaptation/scripts"
python -X utf8 adapt_book_units.py
python -X utf8 validate_book_units.py
```

当前结果：`PASS: refs=34040 reproduced=34040 anchors=15 errors=0`。

## 6. 诚实边界（未做）

- 未建任何正式卡（不写 `02-units/units/`）、未建正式关系边、未建图卡/图谱。
- 未做语义裁决：类型、角色、准入、关系端点与方向、名称规范形式都需 Agent 依手册逐条判读。
- 未替用户选生效基线；`active_system_id = null`。
- 用户硬约束 U1–U5（逐章精读、每小节都读、三类提取、不抽样、全书同粒度）由 `chapters/CHAPTER-DISCOVERY.md` 承载；本步只到「发现候选」层，语义提取需 Agent 逐小节精读补足。
