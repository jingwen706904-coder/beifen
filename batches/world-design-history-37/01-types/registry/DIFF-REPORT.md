# 知识元类型体系差异报告（自动生成，不裁决）

> 由 `adapt_types.py` 从登记的真实规范文档抽取。本报告只呈现差异，
> **不合并体系、不判定哪套正确、不替用户选定生效基线**。

## 1. 已适配的体系

| system_id | 类型数 | 公共必需字段 | 条件/可选字段 | 类型专有字段条目 | 文档数 |
|---|---:|---:|---:|---:|---:|
| `kds-15` | 15 | 14 | 0 | 0 | 1 |
| `info-ku-8` | 8 | 12 | 37 | 161 | 1 |
| `pnp-9` | 9 | 17 | 13 | 0 | 2 |
| `wf-v4.0-8` | 8 | 12 | 30 | 202 | 4 |

## 2. 类型集合差异

| 类型标识 | `kds-15` | `info-ku-8` | `pnp-9` | `wf-v4.0-8` |
|---|---|---|---|---|
| `archive` | — | — | ✓ | — |
| `event` | ✓ | ✓ | ✓ | ✓ |
| `family` | ✓ | — | ✓ | — |
| `institution` | ✓ | ✓ | ✓ | ✓ |
| `person` | ✓ | ✓ | ✓ | ✓ |
| `place` | ✓ | ✓ | ✓ | ✓ |
| `procedure` | — | ✓ | ✓ | ✓ |
| `publication` | ✓ | ✓ | — | ✓ |
| `term` | ✓ | ✓ | ✓ | ✓ |
| `work` | ✓ | ✓ | ✓ | ✓ |
| `工序` | ✓ | — | — | — |
| `建筑` | ✓ | — | — | — |
| `政治主体` | ✓ | — | — | — |
| `文化` | ✓ | — | — | — |
| `文明` | ✓ | — | — | — |
| `档案` | ✓ | — | — | — |
| `观念` | ✓ | — | — | — |

说明：

- 对齐只依据 `aliases-observed.json` 中**文档明确出现的中英同现**（如「人物（person）」）；未观测到同现的中文名保持原文，绝不手工指派英文 id。
- 中文名与英文 id 在同一列混用，正说明各来源写法不同；本表不把它们强行统一。
- 「—」表示该体系文档未写出此类型，**不等于判定该体系不支持**，只是本次未观测到。

## 3. 各体系的类型清单与直接出处

### `kds-15` — KDS 手册 · 15 类

- `person` / 人物 — 出处 `知识蒸馏系统搭建手册(1).md` L217
- `family` / 家族 — 出处 `知识蒸馏系统搭建手册(1).md` L218
- `institution` / 机构 — 出处 `知识蒸馏系统搭建手册(1).md` L219
- `(未写出英文 id)` / 政治主体 — 出处 `知识蒸馏系统搭建手册(1).md` L220
- `(未写出英文 id)` / 文明 — 出处 `知识蒸馏系统搭建手册(1).md` L221
- `(未写出英文 id)` / 文化 — 出处 `知识蒸馏系统搭建手册(1).md` L222
- `place` / 地点 — 出处 `知识蒸馏系统搭建手册(1).md` L223
- `(未写出英文 id)` / 建筑 — 出处 `知识蒸馏系统搭建手册(1).md` L224
- `work` / 作品 — 出处 `知识蒸馏系统搭建手册(1).md` L225
- `publication` / 出版物 — 出处 `知识蒸馏系统搭建手册(1).md` L226
- `(未写出英文 id)` / 档案 — 出处 `知识蒸馏系统搭建手册(1).md` L227
- `term` / 术语 — 出处 `知识蒸馏系统搭建手册(1).md` L228
- `(未写出英文 id)` / 观念 — 出处 `知识蒸馏系统搭建手册(1).md` L229
- `event` / 事件 — 出处 `知识蒸馏系统搭建手册(1).md` L230
- `(未写出英文 id)` / 工序 — 出处 `知识蒸馏系统搭建手册(1).md` L231

### `info-ku-8` — INFO-KU · 8 类完整写作示范

- `person` / 人物 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L215
- `institution` / 机构 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L245
- `place` / 地点 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L273
- `work` / 作品 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L298
- `publication` / 出版物 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L329
- `term` / 术语 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L364
- `procedure` / 规程 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L394
- `event` / 事件 — 出处 `知识元分析/INFO-KU/知识元内容与字段详细说明.md` L422

### `pnp-9` — PNP-KU · 九类写作格式

- `person` / 人物 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L160
- `family` / 家族 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L161
- `institution` / 机构与政治实体 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L162
- `place` / 地点及建筑空间 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L163
- `work` / 艺术作品与设计对象 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L164
- `archive` / 文献与档案 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L165
- `term` / 概念与术语 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L166
- `procedure` / 程序、机制与惯例 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L167
- `event` / 事件 — 出处 `知识元分析/PNP-KU/knowledge-unit-writing-guide.md` L168

### `wf-v4.0-8` — workflow 副本 v4.0 · 8 类

- `person` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L17
- `institution` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L18
- `place` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L19
- `work` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L20
- `publication` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L21
- `term` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L22
- `procedure` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L23
- `event` / — — 出处 `COPYS(1)/knowledge-distillation-workflow/01-domain/taxonomy-registry.md` L24

## 4. 公共字段要求差异（同名类型 / 同名不同要求）

| 字段 | 各体系标注的 requirement |
|---|---|
| `aliases` | `kds-15`: optional; `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `authority_sources` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `confidence` | `kds-15`: derived; `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `conflicts` | `kds-15`: optional; `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `consensus` | `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `disambiguation` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `doc_id` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `evidence_status` | `kds-15`: derived; `info-ku-8`: conditional; `pnp-9`: required; `wf-v4.0-8`: optional |
| `hierarchy_scope_note` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `language_original` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `last_verified` | `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `name_ascii` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `name_latinized` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `name_original` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `name_zh` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `primary_dimension` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `primary_domain` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `primary_theme` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `related` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `relations` | `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |
| `review_due` | `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `role_in_theme` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `script_original` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `secondary_dimensions` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `secondary_domains` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `secondary_themes` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `source_count` | `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `sub_type` | `kds-15`: optional; `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |
| `tags` | `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |
| `topic_memberships` | `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |
| `translation_note` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `translation_status` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `verification_level` | `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |
| `verification_methods` | `info-ku-8`: conditional; `wf-v4.0-8`: optional |
| `version` | `info-ku-8`: required; `pnp-9`: conditional; `wf-v4.0-8`: required |
| `weak_associations` | `info-ku-8`: conditional; `pnp-9`: conditional; `wf-v4.0-8`: optional |

## 5. 未裁决事项（留给第四步边界审查）

1. 生效基线未选定：`active-types.json` 的 `active_system_id` 为 `null`，需用户确认后才写死。
2. 结构节点不是知识元：`structure_nodes` 单列，不得并入类型集。
3. 废弃类型与类型演化：`deprecated_types` 只记录文档写出的映射，不据此改动任何体系。
4. 同一中文名在不同体系可能指不同对象范围（如 place 是否含建筑、institution 是否含政治实体），本步不裁决。

