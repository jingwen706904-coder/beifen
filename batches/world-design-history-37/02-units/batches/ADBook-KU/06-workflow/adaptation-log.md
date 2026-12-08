# 机械适配记录（A 类）

> 生成：2026-12-07。A 类只含 L0/L1，均已实施，带回滚说明。

## A-01 · 固化 11 个适用类型 → 10 个目录的映射（family/polity/civilization/archive 不建目录）

- 风险级：`L0`；状态：已实施
- 理由：类型适配结论已定；目录映射是机械参数
- 落点：`06-workflow/workflow-baseline.json#dir_map`
- 回滚：删除 baseline 中 dir_map 并重跑 observe_workflow.py；不影响任何卡片
- 证据：`my-agent/02-units/batches/ADBook-KU/01-rules/type-adaptation.json` L1027 「"coverage": {」

## A-02 · 同名消歧的 slug 规则：中文姓名 + 生卒年或机构后缀（如 brandt-edgar-1880 / bernhard-lucian）

- 风险级：`L1`；状态：已实施
- 理由：人名索引出现 4 组同姓多条，现有 slug 规则不足以消歧
- 落点：`06-workflow/workflow-baseline.json#slug_rule`
- 回滚：恢复 slug_rule 为默认值；已建卡文件名不在本次自动改名范围内
- 证据：`my-agent/02-units/batches/ADBook-KU/04-processing/book-index.json` L139 「"name": "Brandt",」

## A-03 · 证据表转义规则：竖线转义为 \|，九列顺序固定

- 风险级：`L0`；状态：已实施
- 理由：原文含竖线与长段落，不转义会破坏表格结构
- 落点：`05-scripts/build_units.py#esc_cell（已实现）`
- 回滚：无副作用的渲染参数，回滚即改回直出
- 证据：`my-agent/02-units/batches/ADBook-KU/03-knowledge/evidence/buildings/cathay-hotel.md` L5 「| evd-cathay-hotel-001 | units/buildings/cathay-hotel | 描述 | ADB06 | L798 | 1929年建成，原名“华懋饭店”，位于上海南京东路20号。 | basic_fact |」

## A-04 · 覆盖率分母口径：以图注数（497）为分母，人名索引（232）单列，不混算

- 风险级：`L0`；状态：已实施
- 理由：图注与人物是两种对象，混算会虚高覆盖率
- 落点：`06-workflow/workflow-baseline.json#coverage_rule`
- 回滚：改回旧口径并重算台账；台账为派生文件
- 证据：`my-agent/02-units/batches/ADBook-KU/README.md` L4 「> 文本：两份 MinerU 解析稿合并后按原书体例切分为 `02-sources/ADB01–ADB10.md`（497 条图注，全书 PDF 349 页）。」
