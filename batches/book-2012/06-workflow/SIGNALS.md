# 第三步 · 工作流调整信号（ADBook-KU）

> 生成：2026-12-07。每条观测值都带文件 + 行号 + 逐字原文，见 `signals.json`。
> 这些是执行痕迹观测，不是知识结论，也不是已实施的调整。

| 信号 | 类别 | 观测摘要 | 调整类 | 风险 | 规则依据 |
|---|---|---|---|---|---|
| `SIG-01` | type_coverage_gap | 15 类中 11 类适用、2 类边缘、2 类不适用；边缘与不适用类未启用 | B | L2 | L535 |
| `SIG-02` | field_gap | 适用类中 6 类无字段规范；其中 4 类在 info-ku-8 有可参照字段 | B | L2 | L536 |
| `SIG-03` | card_coverage | 首批 105 张卡 vs 全书 497 条图注，按图注口径覆盖率 21.1% | B | L2 | L507 |
| `SIG-04` | relation_records | 105 张卡登记原文关系 48 条（第1章关系表） | C | L1 | L537 |
| `SIG-05` | evidence_granularity | 证据行 733 条，最长 793 字，超过 200 字的 338 条（整行引用） | B | L1 | L534 |
| `SIG-06` | internal_conflict | 卡内登记“待核”事实 1 处（华懋饭店建成年代 1929/1932） | C | L3 | L87 |
| `SIG-07` | same_surname_collision | 人名索引 232 条中同姓多条 7 组：Brandt, Graz, Johnson, Muthesius, Rockefeller, Rosenthal, Waller | A | L1 | L84 |
| `SIG-08` | index_incomplete | 插图索引仅解析出 115 行，远少于 497 条图注（OCR 表结构不完整） | C | L0 | L84 |
| `SIG-09` | mechanical_validation_pass | 第一步 PASS、第二步 PASS | C | L0 | L84 |
| `SIG-10` | chapter_coverage | 10 个文本单元中 7 个已有卡，3 个为非正文单元 | C | L0 | L619 |

## 逐条说明

### SIG-01 · type_coverage_gap

- 摘要：15 类中 11 类适用、2 类边缘、2 类不适用；边缘与不适用类未启用
- 调整类 / 风险级：`B` / `L2`
- 观测：
  - `active_types` = `11` ← `my-agent/02-units/batches/ADBook-KU/01-rules/type-adaptation.json` L1029 「"适用": 11,」
  - `marginal` = `['家族', '政治主体']` ← `my-agent/02-units/batches/ADBook-KU/01-rules/type-adaptation.json` L1045 「"marginal_labels": [」
- 规则依据：L535 ← `知识蒸馏系统搭建手册(1).md` L535 「| 类型/子类新增 | 先入 Other 池，攒够同类再涌现；不得为单个案例新增 |」
- 判定：边缘类是否建 context 卡是用户裁决项，脚本不得代选（L535 不得为单个案例新增）。

### SIG-02 · field_gap

- 摘要：适用类中 6 类无字段规范；其中 4 类在 info-ku-8 有可参照字段
- 调整类 / 风险级：`B` / `L2`
- 观测：
  - `no_field_spec` = `['文化', '地点', '建筑', '出版物', '事件', '工序']` ← `my-agent/02-units/batches/ADBook-KU/01-rules/type-adaptation.json` L211 「"status": "not_stated_in_source",」
  - `cross_system_available` = `['地点', '出版物', '事件', '工序']` ← `my-agent/02-units/batches/ADBook-KU/01-rules/type-adaptation.json` L93 「"field_layer": {」
- 规则依据：L536 ← `知识蒸馏系统搭建手册(1).md` L536 「| 字段缺口 | 进字段候选池，攒够 ≥5 个对象再转正 |」
- 判定：字段缺口按 L536 进候选池；跨体系借用需用户授权，不合并注册表。

### SIG-03 · card_coverage

- 摘要：首批 105 张卡 vs 全书 497 条图注，按图注口径覆盖率 21.1%
- 调整类 / 风险级：`B` / `L2`
- 观测：
  - `units` = `105` ← `my-agent/02-units/batches/ADBook-KU/04-processing/adaptation-stats.json` L2 「"units": 29,」
  - `figures` = `497` ← `my-agent/02-units/batches/ADBook-KU/README.md` L4 「> 文本：两份 MinerU 解析稿合并后按原书体例切分为 `02-sources/ADB01–ADB10.md`（497 条图注，全书 PDF 349 页）。」
- 规则依据：L507 ← `知识蒸馏系统搭建手册(1).md` L507 「1. 登记来源        02-sources/registry.yml」
- 判定：覆盖节奏是流程参数，不是知识结论；是否逐章穷尽由用户定。

### SIG-04 · relation_records

- 摘要：105 张卡登记原文关系 48 条（第1章关系表）
- 调整类 / 风险级：`C` / `L1`
- 观测：
  - `relations` = `48` ← `my-agent/02-units/batches/ADBook-KU/04-processing/relations-ch1.json` L4 「"predicate": "推动传播",」
- 规则依据：L537 ← `知识蒸馏系统搭建手册(1).md` L537 「| 谓词缺口 | 进候选关系池，攒够 ≥5 条或跨 3 来源再评估 |」
- 判定：关系已按原文登记但未做受控谓词映射；受控化与反向投影仍待授权（P-05）。

### SIG-05 · evidence_granularity

- 摘要：证据行 733 条，最长 793 字，超过 200 字的 338 条（整行引用）
- 调整类 / 风险级：`B` / `L1`
- 观测：
  - `max_quote_len` = `793` ← `my-agent/02-units/batches/ADBook-KU/03-knowledge/evidence/buildings/cathay-hotel.md` L7 「| evd-cathay-hotel-003 | units/buildings/cathay-hotel | 年代记载冲突 | ADB06 | L828 | 艺术包容度，而迅速成为沪上建筑和相关装饰的时尚潮流。上海之所以素有“远东巴黎”的」
  - `long_rows` = `338` ← `my-agent/02-units/batches/ADBook-KU/04-processing/validation-units.json` L7 「"evidence_rows": 104」
- 规则依据：L534 ← `知识蒸馏系统搭建手册(1).md` L534 「| 规则变化 | 同步 README.md、07-pipeline.md、08-quality.md 及相关证据规则 |」
- 判定：引文粒度影响证据规则；改动属规则变化，须先提案。

### SIG-06 · internal_conflict

- 摘要：卡内登记“待核”事实 1 处（华懋饭店建成年代 1929/1932）
- 调整类 / 风险级：`C` / `L3`
- 观测：
  - `conflicts` = `1` ← `my-agent/02-units/batches/ADBook-KU/03-knowledge/units/buildings/cathay-hotel.md` L25 「**年代记载冲突**　图注记“1929 年建成”，正文另记“这幢建成于 1932 年的建筑”，两处不一致，待核。 [ADB06，L828]」
- 规则依据：L87 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L87 「L3 冲突、建模和结构变化：专项审查，不自动 apply」
- 判定：冲突属建模问题（L3），只报告并保留，不自动裁定。

### SIG-07 · same_surname_collision

- 摘要：人名索引 232 条中同姓多条 7 组：Brandt, Graz, Johnson, Muthesius, Rockefeller, Rosenthal, Waller
- 调整类 / 风险级：`A` / `L1`
- 观测：
  - `name_entries` = `232` ← `my-agent/02-units/batches/ADBook-KU/04-processing/book-index.json` L2202 「"names": 232,」
  - `duplicate_surnames` = `['Brandt', 'Graz', 'Johnson', 'Muthesius', 'Rockefeller', 'Rosenthal', 'Waller']` ← `my-agent/02-units/batches/ADBook-KU/04-processing/book-index.json` L139 「"name": "Brandt",」
- 规则依据：L84 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L84 「L0 机械检查/索引：允许全量自动化」
- 判定：仅命名与索引层面的机械规则（slug 加生卒/机构后缀），不涉语义。

### SIG-08 · index_incomplete

- 摘要：插图索引仅解析出 115 行，远少于 497 条图注（OCR 表结构不完整）
- 调整类 / 风险级：`C` / `L0`
- 观测：
  - `illustration_rows` = `115` ← `my-agent/02-units/batches/ADBook-KU/04-processing/book-index.json` L1164 「"illustration_rows": [」
- 规则依据：L84 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L84 「L0 机械检查/索引：允许全量自动化」
- 判定：来源质量问题，只记录；不据此补造索引行。

### SIG-09 · mechanical_validation_pass

- 摘要：第一步 PASS、第二步 PASS
- 调整类 / 风险级：`C` / `L0`
- 观测：
  - `step1` = `PASS` ← `my-agent/02-units/batches/ADBook-KU/04-processing/validation-types.json` L2 「"status": "PASS",」
  - `step2` = `PASS` ← `my-agent/02-units/batches/ADBook-KU/04-processing/validation-units.json` L2 「"status": "PASS",」
- 规则依据：L84 ← `COPYS(1)/knowledge-distillation-workflow/.agents/pipeline.md` L84 「L0 机械检查/索引：允许全量自动化」
- 判定：机械通过不等于语义正确（手册 L677）。

### SIG-10 · chapter_coverage

- 摘要：10 个文本单元中 7 个已有卡，3 个为非正文单元
- 调整类 / 风险级：`C` / `L0`
- 观测：
  - `chapters_with_cards` = `7` ← `my-agent/02-units/batches/ADBook-KU/03-knowledge/UNIT-INDEX.md` L3 「共 105 张卡，覆盖 11 类。索引由 `05-scripts/rebuild_index.py` 扫描磁盘生成，不手写。」
- 规则依据：L619 ← `知识蒸馏系统搭建手册(1).md` L619 「**检查点**：分类账（`04-processing/catalog/`）记录 admit / pending / reject；reject 记 mention。」
- 判定：覆盖台账按真实文件行生成，不补造章节。
