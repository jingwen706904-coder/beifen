---
name: adapt-ku-types
description: 第一步技能：把真实规范文档自动适配成「知识元类型 + 内容与字段」注册表，逐条带原文行号溯源。
trigger:
  - 用户给出新的类型规范 / 字段说明 / 写作指南
  - 用户要求「适配知识元类型」「新增一套类型体系」「类型注册表更新」
  - 检测到来源文件哈希变化（需重新适配）
stage: 1
status: implemented
next_hop: adapt-ku-units（第二步，引擎已实现并 PASS；正式建卡待基线 + 章节）
---

# adapt-ku-types · 知识元类型自动化适配

## 1. 这个技能做什么

把**已存在的、真实的类型规范文档**自动转成机器可读的类型注册表：

```
规范文档（只读） → adapt_types.py → registry/<system_id>.json
                                  → DIFF-REPORT.md / TYPE-FIELD-TABLE.md
                 → validate_types.py → reports/validation.*
```

它适配的是**类型定义**（有哪些类型、每类写什么内容与字段、什么必填、什么进关系层），
**不是**具体知识元。本技能不产出任何一张卡。

## 2. 输入

| 输入 | 文件 | 要求 |
|---|---|---|
| 来源登记 | `01-types/source-registry.json` | 只登记磁盘上真实存在的文件；路径相对知识库根目录 |
| 适配规则 | `01-types/adapt-profiles.json` | 声明从哪个锚点、哪一列抽什么；不写死类型和字段 |
| 结构契约 | `01-types/type-spec.schema.json` | 产出对象的数据结构 |

新增一套规范时：在 `source-registry.json` 加一条 system + documents，在
`adapt-profiles.json` 加一个 profile（可复用 `table / fenced / yaml_keys / bold_fields /
numbered_list / heading_types / paragraph / subtype_enum` 八种抽取器），重跑即可。

## 3. 执行

```bash
cd 01-types/scripts
python -X utf8 adapt_types.py --dry-run   # 先看统计
python -X utf8 adapt_types.py             # 生成注册表与报告
python -X utf8 validate_types.py          # 必须 PASS 才算机械通过
```

## 4. 输出

| 文件 | 内容 |
|---|---|
| `registry/<system_id>.json` | 每套体系独立的类型 + 字段注册表，逐条附 `source_refs` |
| `registry/aliases-observed.json` | 只从文档中英同现观测到的别名，用于跨体系对齐 |
| `registry/DIFF-REPORT.md` | 四套体系的类型集合与字段要求差异，**只呈现不裁决** |
| `registry/TYPE-FIELD-TABLE.md` | 人可读总表，每行带 `L行号` |
| `registry/active-types.json` | 生效基线；默认 `null`，**脚本永不替用户选定** |
| `reports/adaptation-log.md` | 每个抽取项的行区间、产出条数、未决项 |
| `reports/validation.*` | 溯源可复现性、占位符、枚举、来源漂移校验 |

## 5. 硬约束（违反即停止）

1. 源文件不存在 → 直接失败，**不猜内容、不造字段**。
2. 文档没写出英文 type id → `id: null` + `id_status: not_stated_in_source`，
   不许按常识补 `civilization / culture / architecture ...`。
3. 文档只给「字段数/核心字段」→ 存 `type_field_observations`，不展开成字段清单。
4. 文档用中文描述字段分组（如 PNP 的「独立字段／条目」）→ 存 `content_groups`，
   不拆成英文机器字段名。
5. 示例代码块里的 `<占位值>` 一律不是字段值；只登记 key。
6. 不同体系并列保存；structure node、claim、废弃类型不并入 `types`。
7. `requirement` 只能来自来源明确表述；来源没说必填性就写 `unspecified` + `requirement_basis`。
8. 机械通过 ≠ 语义正确；校验脚本不判类型、不判关系方向、不判知识结构。

## 6. 完成判据

- `validate_types.py` 返回 `PASS`（0 错误）；
- 每条类型/字段的 `quote` 都能在源文件对应行逐字复现；
- `active-types.json` 保持用户的选择（未选则为 `null`）；
- 没有读取设计史章节，没有生成具体知识元。

## 7. 下一跳

用户确认 `active_system_id` 后，才进入第二步 `adapt-ku-units`：
按该体系的 `FieldSpec` 建卡。类型边界问题（无法归类、字段缺口、关系缺口）留到第四步审查。
