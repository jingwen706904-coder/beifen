---
name: my-agent
version: 0.7.0
stage: 4-of-4
status: 真实《世界设计史》到位（45 PDF + 45 full.md + 791 图）。第一步真实书重做 2774 SourceRef PASS；第二步真实书发现 1034 段/10617 对象候选/5029 关系候选/649 图注候选、34040 SourceRef PASS、0 建卡。第三步基于真实执行痕迹适配：12 信号/10 提案全部未授权、1 条 A 类机械适配（真实章节层级 [1,2]，可回滚）、覆盖台账 1071 行 READY_FOR_AGENT_READING，1225 SourceRef PASS；第四步重锚 444 SourceRef PASS。全局基线仍未选，正式建卡待 Agent 语义精读 + 用户确认
owner: 用户
---

# my-agent · 自己的知识蒸馏 Agent

## 一、这是什么

一个属于用户自己的知识蒸馏 Agent：把**真实规范**读成可用的知识元类型体系，
把**真实来源文本**里的具体对象读成带逐行证据的四层候选卡，
把**阅读提炼流程本身**读成可版本化、可观测、可调整的工作流，
再对**类型体系自身的边界**做审查与发现。
它不是 `COPYS(1)/knowledge-distillation-workflow` 的复制品——那份是别人的完整工作流存档，
本 agent 只把它当成**可对照的规范来源**，不继承它的脚本、门禁与目录约定。

工作对象：人文社科材料（当前目标为《世界设计史》），最终走「逐章逐小节精读 → 知识元 / 知识关系 / 示例图 → 知识图谱」。

## 二、四步路线

| 步 | 做什么 | 状态 |
|---|---|---|
| 1 | 自动化适配**知识元类型**（类型 + 内容与字段） | ✅ 四套并列注册表 + 差异报告，校验 PASS |
| 2 | 自动化适配**具体知识元** | 🟡 引擎 PASS；selftest 语料回读 + 真实 Art Deco 批次；`--mode ingest` 仍 `NO_INPUT` |
| 3 | 自动化适配**工作流调整** | 🟡 引擎 PASS；基线 v0.1、10 信号、8 提案；另有真实「实源工作流」工作台 |
| 4 | 自动化适配**类型边界审查与发现** | ✅ 引擎 PASS：用真实批次审查，0 晋升；发现/图谱 `NOT_READY`；《世界设计史》台账 0 行、`ADBook-KU` 真实目录台账 85 行 |

完整接口见 `contracts/four-step-contract.md`。

**诚实边界（重要）**：

- 第二步 `corpus/` 的 18 张卡来自 `知识元分析/PNP-KU/examples.md`，是**回归夹具**，
  `not_a_formal_card = true`，不是《世界设计史》知识元。
- 知识库里另有**真实执行过的** `02-units/batches/ArtDeco-KU/`（20 篇装饰艺术论文、56 张正式卡）
  与 `03-workflow/实源工作流/`（339 个逐段阅读段）。第四步以它为真实审查输入。
  但批次 README 明写「未做逐小节穷尽提取」、`status.json.chapters = 0`——
  **它是论文批次，不是《世界设计史》章节精读**，不得把 339 段冒充章节覆盖台账。
- 全局 `active-types.json.active_system_id = null`；批次自带 `system_id = kds-15`，
  两套配置如实并存，第四步没有替用户改全局取值。
- 《世界设计史》章节 PDF 当前仍不在知识库（全库 PDF 计数 0、`chapter-inventory.file_count = 0`）；
  该侧章节覆盖台账 0 行，未生成任何章名、节名或小节名。
- 知识库里另有**第二本真实书** `02-units/batches/ADBook-KU/`《装饰艺术运动》（高兵强等，2012），
  按原书体例切成 `ADB01–ADB10.md`、349 页、497 条图注，`ADB03.md` 是真实中文目录。
  它只完成第一步类型适配（`no_units = true`、未建卡）；第四步用它的目录生成 **85 行逐小节结构台账**
  （68 个最细小节），三类提取全部「未提取」——**它不是《世界设计史》，也不是已精读结果**。

## 三、十二条铁律

1. **不编造**：任何类型、字段、值、路径、引文都必须能回查到真实来源行号。规则原文见 `contracts/no-fabrication.md`。
2. **Agent 做语义，脚本做机械**：脚本不判类型、不判准入、不判关系方向、不判知识结构、不自动补写引文（手册 L202）。
3. **一条信息只在一个层**：对象属性进内容，与他者联系进关系，来源定位进证据/元数据。
4. **来源只读**：原始 PDF、规范文档不改写、不删除。
5. **状态诚实**：`pending` 不是 `admit`；审阅完成 ≠ 支持成立；机械通过 ≠ 语义通过；门槛达成 ≠ 可实施。
6. **体系并列不合并**：四套规范独立保存，差异只报告，不擅自产出「标准类型表」。
7. **不跳步**：基线未锁定不建**正式**卡；章节未交付不提取；缺口未攒够不新增类型。`selftest` 回读不算正式结果。
8. **不替用户裁决**：生效基线由用户确认；脚本永不自动选定或合并体系，也不替 P4 写单一区分判定问。
9. **规则调整不自动生效**：L0 机械参数可自动适配但须留痕可回滚；L2/L3 语义与规则只生成提案，
   须 8.5 门槛 + Agent 语义复核 + 用户显式授权；未确认不得记为 implemented。
10. **发现与图谱不自动涌现**：计数达 20 KU 不等于触发增量发现（P7 / L817 纯语义推理）；
    图谱是派生层，关系未过门禁、结构未裁决时一律 `NOT_READY`，不造节点/边/层级归属。
11. **语料独立性不混算**：selftest 回归夹具与真实批次的缺口分别入池、分别计数，
    不同独立性组不得合并凑 L537 门槛。
12. **行号实时解析**：全部规则锚定在运行时从磁盘解析，找不到或不唯一即终止；来源漂移即重跑适配与校验。

## 四、目录与权威优先级

```
my-agent/
├── AGENTS.md                    本总纲（最高优先）
├── contracts/                   四步契约、不编造规则
├── skills/
│   ├── 01-adapt-types/          第一步技能
│   ├── 02-adapt-units/          第二步技能
│   ├── 03-adapt-workflow/       第三步技能
│   └── 04-boundary-review/      第四步技能
├── 01-types/                    第一步（唯一类型权威）
│   ├── scripts/                 adapt_types.py + validate_types.py
│   └── registry/                四套注册表 / 差异报告 / 字段总表 / active-types.json
├── 02-units/
│   ├── scripts/                 adapt_units.py + validate_units.py
│   ├── corpus/                  selftest 回归夹具（非正式）
│   ├── units/                   正式卡库（当前为空）
│   └── batches/ArtDeco-KU/      真实执行过的论文批次（20 篇 / 56 卡）
├── 03-workflow/
│   ├── scripts/                 adapt_workflow.py + validate_workflow.py
│   ├── config/ versions/ observations/ proposals/ chapters/ reports/
│   └── 实源工作流/              真实逐段工作台（339 段 / 527 图示行 / book_root 章节入口）
├── 04-boundary/                 第四步
│   ├── boundary.schema.json / config/boundary-rules.json（42 锚定）
│   ├── scripts/                 adapt_boundary.py + validate_boundary.py
│   ├── reviews/                 类型边界审查 / 门槛核算
│   ├── pools/                   32 条缺口池（全 in_pool）
│   ├── discovery/               五层发现状态 + 图谱 NOT_READY
│   ├── chapters/                章→节→小节覆盖台账（设计史 0 行 / ADBook 真实目录 85 行）
│   └── reports/                 闭环状态 / 校验报告 / run-status
└── sources/                     章节文件清单（仅登记，不读取）
```

优先级：`AGENTS.md` → `contracts/` → `skills/*/SKILL.md` →
`01-types/type-spec.schema.json` → `02-units/unit-card.schema.json` →
`03-workflow/workflow.schema.json` → `04-boundary/boundary.schema.json` →
`01-types/registry/*.json` → `README.md`。
**类型事实以 registry 为准，registry 以磁盘源文件为准**。

## 五、当前磁盘事实（2026-12-07）

- 第一步：4 套真实体系 `kds-15`(15 类) / `info-ku-8`(8 类) / `pnp-9`(9 类) / `wf-v4.0-8`(8 类)；
  `742` 条目 / `828` 条溯源 / `0` 错误。
- 第二步：18 张 selftest 候选卡 / `6172` 条 SourceRef；`validate_units.py` = PASS、0 错误；正式卡 0 张。
- 第三步：38 个锚定、10 信号、8 提案（0 实施、0 可授权）、A 类 0 条；
  `validate_workflow.py` = PASS（107 引用 / 21 观测重算 / 0 错误）；覆盖台账 0 行。
- 第四步：42 个锚定、440 条 SourceRef 全复现；15 类 vs 实际 11 类、P4 判定问 11/11 逐字一致、
  5 组相邻类型对待裁决、32 条缺口池、0 晋升、发现 `triggered = false`、图谱 `NOT_READY`；
  真实目录台账 85 行（最细小节 68 行）；`validate_boundary.py` = PASS / 0 错误。
- 真实批次：20 篇文献、339 个阅读段 / 7942 行、56 张正式卡、11 条候选关系、527 条图示行、
  161 条未定位图像引用、2 段三项复读记录。
- `active-types.json.active_system_id = null` —— **待用户确认**。
- 《世界设计史》章节：本次会话初期曾观测到 `世界设计史I/II_章节切分` 目录，
  之后多次复核均不在知识库路径下、全库 PDF 计数 0；如实记录，不推断原因、不编造文件名。
- 四轮都没有改动知识库里任何原有文件，没有打开任何设计史章节 PDF。

## 六、下一步需要用户决定

1. **选定生效类型体系**（四选一，或明确写出混合规则）：真实批次已用 `kds-15`，
   但全局基线仍为 `null`；设计史会出现文明、文化、政治主体、建筑，`kds-15` 覆盖更全，这只是建议。
2. **交付《世界设计史》章节**：确认起始章与提供方式；把 `03-workflow/实源工作流/配置.json`
   的 `book_root` 指向含 `*_解析结果/第N章/full.md` 的目录后，
   第三步 `--mode chapters` 与第四步 `--mode chapters` 会按真实标题层级生成逐小节台账，
   每小节精读提取知识元 / 知识关系 / 示例图。
   粒度样板已用 `ADBook-KU` 真实中文目录跑通（85 行、68 个最细小节），但设计史侧尚未验证。
3. **是否授权第四步做语义裁决**：5 组相邻类型的 P4 单一区分判定问、
   「设计」3 条关系的再评估、56 张卡是否触发一次增量发现——都需 Agent 逐条语义复核 + 你的确认。
4. **示例图是否升级为独立类型**：当前按图示证据资产处理；161 条引用缺的是本地图片文件，
   属资产可用性缺口，本步判定不新增类型。
5. **图谱何时渲染**：需等正式 `relations.json` 与结构层级裁决后才按手册 L523 重建、L652 校验。
