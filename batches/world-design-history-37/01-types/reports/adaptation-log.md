# 第一步适配运行日志

- 生成时间：2026-12-07 20:04:18
- 适配体系数：4
- 观测到的中英同现条数：86

## 每个体系的抽取明细

### `kds-15`

| 抽取项 | kind → emit | 命中行区间 | 产出条数 | 状态 |
|---|---|---|---:|---|
| `kds.types` | table → types | L213–L232 | 15 | OK |
| `kds.admission_questions` | numbered_list → admission_questions | L272–L278 | 4 | OK |
| `kds.decision_order` | fenced → decision_rules | L233–L252 | 1 | OK |
| `kds.subtype_note` | paragraph → decision_rules | L255–L260 | 1 | OK |
| `kds.common_fields` | table → common_fields | L305–L323 | 14 | OK |
| `kds.content_sections` | fenced → content_sections | L326–L335 | 5 | OK |
| `kds.type_field_observations` | table → type_field_observations | L343–L354 | 5 | OK |

### `info-ku-8`

| 抽取项 | kind → emit | 命中行区间 | 产出条数 | 状态 |
|---|---|---|---:|---|
| `info.types` | heading_types → types | L211–L431 | 8 | OK |
| `info.common_fields.required` | table → common_fields | L73–L89 | 12 | OK |
| `info.common_fields.conditional` | table → conditional_fields | L90–L124 | 30 | OK |
| `info.legacy_name_fields` | table → conditional_fields | L127–L138 | 7 | OK |
| `info.nested.sources` | table → nested_fields | L143–L160 | 9 | OK |
| `info.nested.relations` | table → nested_fields | L161–L181 | 16 | OK |
| `info.nested.topic` | table → nested_fields | L184–L194 | 4 | OK |
| `info.verification_levels` | table → enum_observations | L195–L210 | 7 | OK |
| `info.type_fields::person` | table → type_specific_fields | L215–L244 | 21 | OK |
| `info.type_fields::institution` | table → type_specific_fields | L245–L272 | 19 | OK |
| `info.type_fields::place` | table → type_specific_fields | L273–L297 | 16 | OK |
| `info.type_fields::work` | table → type_specific_fields | L298–L328 | 22 | OK |
| `info.type_fields::publication` | table → type_specific_fields | L329–L363 | 26 | OK |
| `info.type_fields::term` | table → type_specific_fields | L364–L393 | 21 | OK |
| `info.type_fields::procedure` | table → type_specific_fields | L394–L421 | 19 | OK |
| `info.type_fields::event` | table → type_specific_fields | L422–L448 | 17 | OK |

### `pnp-9`

| 抽取项 | kind → emit | 命中行区间 | 产出条数 | 状态 |
|---|---|---|---:|---|
| `pnp.types` | table → types | L158–L171 | 9 | OK |
| `pnp.common_fields.required` | table → common_fields | L19–L42 | 17 | OK |
| `pnp.common_fields.conditional` | table → conditional_fields | L43–L60 | 13 | OK |
| `pnp.content_skeleton` | fenced → content_sections | L92–L129 | 2 | OK |
| `pnp.generic_entry_groups` | table → content_groups | L140–L150 | 8 | OK |
| `pnp.type_groups::person` | table → content_groups | L172–L204 | 12 | OK |
| `pnp.type_groups::family` | table → content_groups | L205–L235 | 12 | OK |
| `pnp.type_groups::institution` | table → content_groups | L236–L265 | 11 | OK |
| `pnp.type_groups::place` | table → content_groups | L266–L308 | 15 | OK |
| `pnp.type_groups::work` | table → content_groups | L309–L341 | 12 | OK |
| `pnp.type_groups::archive` | table → content_groups | L342–L372 | 12 | OK |
| `pnp.type_groups::term` | table → content_groups | L373–L400 | 9 | OK |
| `pnp.type_groups::procedure` | table → content_groups | L401–L429 | 10 | OK |
| `pnp.type_groups::event` | table → content_groups | L430–L458 | 10 | OK |
| `pnp.relation_record_fields` | table → relation_fields | L485–L504 | 13 | OK |

### `wf-v4.0-8`

| 抽取项 | kind → emit | 命中行区间 | 产出条数 | 状态 |
|---|---|---|---:|---|
| `wf.types` | table → types | L13–L25 | 8 | OK |
| `wf.structure_nodes` | table → structure_nodes | L26–L34 | 4 | OK |
| `wf.deprecated_types` | table → deprecated_types | L49–L59 | 6 | OK |
| `wf.common_fields.required` | yaml_keys → common_fields | L5–L26 | 12 | OK |
| `wf.common_fields.optional` | yaml_keys → conditional_fields | L27–L67 | 30 | OK |
| `wf.type_priority_fields` | table → type_specific_fields | L97–L111 | 56 | OK |
| `wf.body_sections` | numbered_list → content_sections | L5–L17 | 6 | OK |
| `wf.body_type_fields::person` | bold_fields → type_specific_fields | L57–L72 | 9 | OK |
| `wf.body_type_fields::institution` | bold_fields → type_specific_fields | L73–L86 | 7 | OK |
| `wf.body_type_fields::place` | bold_fields → type_specific_fields | L87–L99 | 6 | OK |
| `wf.body_type_fields::work` | bold_fields → type_specific_fields | L100–L114 | 8 | OK |
| `wf.body_type_fields::publication` | bold_fields → type_specific_fields | L115–L130 | 9 | OK |
| `wf.body_type_fields::term` | bold_fields → type_specific_fields | L131–L149 | 8 | OK |
| `wf.body_type_fields::procedure` | bold_fields → type_specific_fields | L150–L167 | 7 | OK |
| `wf.body_type_fields::event` | bold_fields → type_specific_fields | L168–L185 | 7 | OK |
| `wf.taxonomy_tree` | fenced → decision_rules | L125–L147 | 1 | OK |
| `wf.naming_prohibitions` | fenced → decision_rules | L62–L96 | 1 | OK |
| `wf.yaml_type_fields::person` | yaml_keys → type_specific_fields | L163–L180 | 11 | OK |
| `wf.yaml_type_fields::institution` | yaml_keys → type_specific_fields | L183–L197 | 10 | OK |
| `wf.yaml_type_fields::term` | yaml_keys → type_specific_fields | L200–L216 | 10 | OK |
| `wf.yaml_type_fields::procedure` | yaml_keys → type_specific_fields | L219–L235 | 11 | OK |
| `wf.yaml_type_fields::event` | yaml_keys → type_specific_fields | L238–L255 | 8 | OK |
| `wf.yaml_type_fields::publication` | yaml_keys → type_specific_fields | L280–L311 | 19 | OK |
| `wf.yaml_type_fields::place` | yaml_keys → type_specific_fields | L314–L328 | 7 | OK |
| `wf.body_bold_work` | bold_fields → type_specific_fields | L258–L277 | 9 | OK |
| `wf.work_format_note` | paragraph → decision_rules | L258–L261 | 1 | OK |
| `wf.subtype_enums` | subtype_enum → sub_type_enums | L163–L330 | 7 | OK |

## 边界声明

- 本日志只统计机械抽取结果；「产出条数」不等于「语义正确」，也不等于「字段必填」。
- 未读取任何设计史章节 PDF；未生成任何具体知识元。
- 未替用户选定生效类型体系。

