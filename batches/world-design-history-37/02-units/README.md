# 第二步 · 自动化适配具体知识元

[装饰艺术文献批次](batches/ArtDeco-KU/README.md) 已交付。20篇文献的具体知识元使用批次级 KDS-15 配置，入口含按文献索引、卡片和证据表。下文说明旧的自测引擎及其默认 ingest 目录。

**状态：引擎已实现并用真实语料回归通过；正式卡库 `units/` 仍为空。**

本步交付的是**能力**，不是你设计史知识库里的知识元：一个来源无关的「具体对象 → 四层结构化卡」适配器，
以及让它可被信任的逐行溯源校验。所有登记值都来自磁盘上真实存在的文件，带 `path + 行号 + 逐字原文`。

## 1. 两种运行模式（门禁是刻意的）

| 模式 | 输入 | 产出 | 当前状态 |
|---|---|---|---|
| `selftest` | `知识元分析/PNP-KU/examples.md`：18 篇真实完整卡片源稿（5908 行） | `corpus/` 下的候选卡、分类账、缺口池、观察报告 | ✅ 已跑通，`PASS` |
| `ingest` | 第三步用户交付、且已在 `sources/` 登记的设计史章节 | 正式知识元卡（写入 `units/`） | ⬜ `NO_INPUT` 空转 |

门禁依据：`01-types/type-spec.schema.json` 规定 `active_system_id = null` 时不得启动**正式建卡**。
`selftest` 是**语料回读**，产出 `not_a_formal_card = true`、不写入 `units/`，因此不受该门禁约束，
但也**不构成第二步的正式结果**。当前 `ingest` 如实报告两个 blocker：基线未选、章节未交付，`cards_written: 0`。

> 那 18 张卡里的对象是哈斯克尔、卡拉瓦乔、阿尔多布兰迪尼家族、罗马、威尼斯等，
> 来自知识库里另一份真实语料，**不是《世界设计史》的知识元**，不冒充你的成果。

## 2. 本轮真实数字

| 项 | 值 |
|---|---:|
| 真实来源 | 1 个文件，5908 行 / 700267 字节 |
| 切分出的真实卡源稿 | 18 |
| 候选卡 | 18（全部 `my_agent_decision = pending`） |
| SourceRef（逐行溯源） | 6172 条，去重后 4717 个真实行 |
| 正文关系记录行 | 621（受控谓词命中 584、未受控候选 37） |
| frontmatter `relations:` 字段行 | 948 |
| 图号/图注/`image_assets` 字面观测 | 140 |
| 正式卡 | **0** |
| 校验 | `PASS`，0 错误 / 0 警告 |

## 3. 怎么跑

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/02-units/scripts"

python -X utf8 adapt_units.py                 # selftest：真实语料回读（默认）
python -X utf8 validate_units.py              # 逐条回磁盘复现；必须 PASS
python -X utf8 adapt_units.py --mode ingest   # 正式入口；当前应返回 NO_INPUT

# 第三步章节交付、且基线确认后：
# python -X utf8 adapt_units.py --mode ingest --system kds-15 --source <已登记的章节文件.md>
```

只用 Python 标准库。重跑幂等：覆盖 `corpus/units/*.json`，不累积、不改写任何来源文件。

## 4. 目录

```
02-units/
├── README.md                    本文件
├── source-manifest.json         真实来源 / 受控词表 / 规则文件登记（路径 + 用途）
├── unit-card.schema.json        卡结构契约（四层、两种模式、硬规则）
├── scripts/
│   ├── adapt_units.py           适配引擎：切分 → 四层登记 → 对齐观察 → 分类账/缺口池
│   └── validate_units.py        卡级溯源 + 状态诚实校验
├── corpus/                      selftest 产出（非正式的回归夹具）
│   ├── units/*.json             18 张候选卡
│   ├── ledger.json              admit/pending/reject 分类账
│   ├── gaps.json                缺口池（第四步输入）
│   ├── UNIT-INDEX.md            18 张卡索引（真实对象名 + 行区间 + 每层计数）
│   └── FIELD-OBSERVATIONS.md    字段/类型/谓词/示例图观察报告
├── units/                       正式卡库 —— 当前为空
└── reports/
    ├── adaptation-stats.json / adaptation-log.md
    ├── ingest-status.json       ingest 空转状态（如实记录 blocker）
    └── validation.json / validation.md
```

## 5. 一张卡怎么被「适配」出来

| 层 | 引擎做了什么 | 明确没做什么 |
|---|---|---|
| 元数据 | 逐行登记 frontmatter 写出的 key/value，带行号；`type` 值与四套体系做**精确字符串比对** | 不判类型、不改英文 id、不补 `null` 的 id |
| 内容 | 登记正文中文分组与表格行；关系段落整段排除，保证一条信息只在一层 | 不把中文标签映射成机器字段名 |
| 关系 | 登记关系表格行、方向符号原文、谓词候选、端点原文与链接、证据原文 | 不判方向、不判成立、不自动建边、不为连关系造端点 |
| 证据 | 登记 citation / location / original_quotes / evidence_ref 等原文行；字面观测图号图注 | 不把外项目路径当本地资产、不造图、不造路径 |

另外做三件对齐观察（**都只是并列观察，不裁决**）：

1. 源稿写出的 ASCII 字段名 ↔ 四套体系 `FieldSpec.name` 精确匹配 → 未命中进缺口池；
2. 嵌套短键（如 `citation`、`doc_id`）↔ 第一步登记路径的后缀同现，标注「候选对应，不写回卡字段」；
3. 谓词候选 ↔ `relation-types.yml` 的 67 个受控谓词 + 6 个 legacy 逐字比对。

## 6. 从真实语料里读出的三件事

- **类型覆盖差异被真实卡印证**：`archive` 只在 `pnp-9` 有；`family` 只在 `kds-15`/`pnp-9`；
  `procedure` 在 `kds-15` 中无对应 id（`kds-15` 写的是中文「工序」，英文 id 为 `null`）。
  这正是第一步 `DIFF-REPORT.md` 说的差异，不是猜测。**选哪套基线会直接决定这些卡能不能归类。**
- **这批卡正文用中文表格**，没有 ASCII 粗体字段名，所以 `stated_field_names` 只有 6 个 frontmatter 顶层键；
  「100% 命中」不代表字段体系已被完整验证，报告里已写明。
- **5 张卡关系记录为 0**，源稿在这些卡的「关系记录」下明写「当前没有正式关系…」，
  原文已存入 `layers.relation.section_notes`，**不是漏抽**。另有 140 条图相关字面观测，
  明确标注可能含非图示语境、需 Agent 复核，不视为图示资产。

## 7. 硬约束

1. 有值必有出处；每个 `quote` 都要能回磁盘逐字复现，sha256 漂移即 FAIL。
2. 脚本不判类型、不判准入、不判关系方向（手册 L202）；`pending` 不等于 `admit`（L713、L861）。
3. 不写 `confirmed` / `externally_verified`（field-contract L122）；不伪造本地路径。
4. 缺口只入池、不删除、不自动晋升；门槛摘自手册 L535–537。
5. `active_system_id = null` 时不建正式卡；章节未交付不提取。
6. **机械 PASS 不等于语义正确**：字段值、类型划分、关系成立、图观测是否真为示例图，都留给 Agent / 用户。

## 8. 接第三、四步

- 第三步：确认基线 → 交付章节 → `sources/` 登记 →
  `03-workflow/scripts/adapt_workflow.py --mode chapters` 生成逐小节覆盖台账与精读任务单 →
  `--mode ingest --system <id> --source <path>` 正式建卡 → `validate_workflow.py`。
  第三步引擎已实现并 PASS，章/节/小节切分与结构探测算法已用真实语料 dry-run 验证，
  但**设计史章节仍未交付，真实章节上的切分与提取尚未验证**（`COVERAGE-LEDGER.md` 当前 0 行）。
- 第四步：`04-boundary/scripts/adapt_boundary.py` **已实现并 PASS**，已把 `corpus/gaps.json`、
  `03-workflow/proposals/CHANGE-PROPOSALS.json`、真实批次 `ArtDeco-KU` 与真实书目录 `ADBook-KU`
  一起纳入边界审查（当前 0 晋升、32 条缺口池全部 `in_pool`）。
  若用户裁决改动类型注册表，仍需回到第一步重跑 `adapt_types.py` + `validate_types.py` 形成闭环。

详见 `contracts/four-step-contract.md` 第 2 节。
