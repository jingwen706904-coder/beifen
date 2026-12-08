# 第二步 · 字段 / 类型 / 谓词对齐观察（基于真实语料，不裁决）

> 对齐方式只有**精确字符串匹配**：把源稿里明确写出的 ASCII 字段名，
> 与第一步四套体系 `FieldSpec.name` 逐一比对；中文标签只观察不映射。
> 未命中即记为缺口，**不改名、不补英文 id、不新增字段**。

## 1. 四套体系的字段命中（按卡合计）

| 体系 | 登记字段总数 | 本次观测到的字段名数 | 命中数 | 命中率 |
|---|---:|---:|---:|---:|
| `kds-15` | 14 | 6 | 6 | 100.0% |
| `info-ku-8` | 215 | 6 | 6 | 100.0% |
| `pnp-9` | 43 | 6 | 6 | 100.0% |
| `wf-v4.0-8` | 143 | 6 | 6 | 100.0% |

> 说明：这批 PNP 卡正文用**中文表格**登记内容，没有写出 ASCII 粗体字段名；
> 因此 `stated_field_names` 只来自 frontmatter 顶层键，命中率高**不代表字段体系已被完整验证**。
> 嵌套字段见 2.5 节的短键候选对应；中文标签只观察、不映射。

## 2. 源稿写出、但四套体系都未登记的字段名（进缺口池）

无。

机械排除的反引号 token（文件名而非字段名）：`relations.csv`。

## 2.5 嵌套短键 → 第一步登记路径（候选对应，不裁决）

> 源稿 frontmatter 只写出短键（如 `citation`、`doc_id`），没有写完整路径。
> 下表路径都是第一步 `FieldSpec.name` 里真实存在的字符串，属后缀同现观察；
> **不是等价断言，不推断路径，也不会写回卡的字段**。
> 另有 6 处首字母大写 token（多行引文里的 `Bibliography:` 一类）被机械排除，已如实计数；
> 「有候选 = 否」的短键同样可能是引文文本，需 Agent 复核，不据此认定字段缺口。

| 短键 | 出现次数 | 第一步登记的路径（真实字符串） | 有候选 |
|---|---:|---|---|
| `accessed` | 2 | 无 | 否（需复核） |
| `bidirectional_required` | 89 | `relations[].bidirectional_required` | 是 |
| `doc_id` | 191 | `doc_id`, `sources[].evidence_ref.doc_id` | 是 |
| `drawbacks` | 1 | 无 | 否（需复核） |
| `evidence_ref` | 191 | `relations[].evidence_ref`, `sources[].evidence_ref` | 是 |
| `location` | 167 | `location`, `sources[].location` | 是 |
| `note` | 11 | `note`, `relations[].note` | 是 |
| `original_quotes` | 100 | `sources[].original_quotes` | 是 |
| `relation_source` | 89 | `relations[].relation_source` | 是 |
| `review_status` | 89 | `relations[].review_status` | 是 |
| `role` | 88 | `role` | 是 |
| `scope` | 89 | `scope` | 是 |
| `sentence_summary` | 167 | `sources[].sentence_summary` | 是 |
| `source_file` | 191 | `source_file`, `sources[].evidence_ref.source_file` | 是 |
| `source_span` | 305 | `source_span`, `sources[].evidence_ref.source_span`, `sources[].original_quotes[].source_span` | 是 |
| `target` | 89 | `relations[].target`, `weak_associations[].target` | 是 |
| `text` | 114 | `sources[].original_quotes[].text` | 是 |
| `time` | 48 | `time` | 是 |
| `url` | 2 | `sources[].url` | 是 |

## 3. 类型标记对齐（只用精确 id 匹配）

| 源稿 type | 精确命中的体系 | 未命中的体系 | 出现卡数 |
|---|---|---|---:|
| `archive` | `pnp-9` | `kds-15`, `info-ku-8`, `wf-v4.0-8` | 2 |
| `event` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |
| `family` | `kds-15`, `pnp-9` | `info-ku-8`, `wf-v4.0-8` | 2 |
| `institution` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |
| `person` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |
| `place` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |
| `procedure` | `info-ku-8`, `pnp-9`, `wf-v4.0-8` | `kds-15` | 2 |
| `term` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |
| `work` | `kds-15`, `info-ku-8`, `pnp-9`, `wf-v4.0-8` | 无 | 2 |

> 文档没写出英文 id 的类型保持 `null`（第一步 `unresolved_ids` 列），不按常识补。

## 4. 关系谓词（受控表逐字比对）

- 关系记录行：621；受控谓词命中：584；legacy 命中：0；未受控候选：37。
- 受控表来源：`COPYS(1)/.../relation-types.yml`，只读比对；方向符号（`←/→/↔`）只记录原文，不判语义。
- 所有关系状态一律 `pending_agent_review`，不自动建边、不为连关系造端点。
- frontmatter `relations:` 下逐行登记的关系字段：948 行，见各卡 `layers.relation.frontmatter_relation_observations`（只登记原文，不判方向、不判成立）。
- 关系记录为 0 的卡共 5 张；源稿在这些卡的「关系记录」下写明「当前没有正式关系…」，原文已存入各卡 `layers.relation.section_notes`，**不是漏抽**。

## 5. 示例图观测

- 字面匹配到的图号／图注／图版／`image_assets` 字样：140 条，逐条带行号与原文，见各卡 `layers.evidence.figure_observations`。
- **这是字面观测，可能仍含非图示语境，需 Agent 语义复核**；不是图示资产登记。
- 第三步交付章节后才按「图示证据资产」处理：不造图、不造路径、不新增类型。

