# 《世界设计史》全书 37 章精读批次

本批次是《世界设计史》（I、II 两卷：45 份章节解析、45 份 MinerU Markdown、791 张图）
的**逐小节全书精读**成果。它与本库已有的 `art-deco`（20 篇论文）、
`book-2012`（《装饰艺术运动》书批）、`design-history-16`（16 篇设计史论文）
**同库并存、各自成批、互不覆盖**。

## 一、数量核对（与磁盘逐项对齐）

| 项 | 数 | 说明 |
|---|---:|---|
| 章 | **37** | 全书 I、II 两卷全部章节 |
| 小节 | **729** | 逐小节建卡，无抽样、无跳节；其中 71 个为空节，只留边界记录 |
| 知识元 | **12,537** | admit 12,099 / pending 421 / reject 17 |
| 知识关系 | **4,541** | 带正式谓词 4,251 / 谓词缺口 290（入边界池，未硬塞） |
| 图示 | **768** | 与知识元关联 733，其中带图注 648 |
| 边界疑点 | **2,397** | 转写缺陷、无图可配、谓词缺口、同名指称、学界争议等 |
| 引文复现 | **17,745 / 17,745** | 每条按「行号 + 逐字子串 + 源文件 sha256」回磁盘复现 |
| 校验结论 | **PASS** | `validate_close_read.py` 全书 37/37 章通过 |

类型与谓词覆盖面：15/15 类型全部被用到，63/67 正式谓词被用到；
未覆盖的 4 条谓词与全部类型缺口都落在边界池，没有新造类型、没有硬塞谓词。

## 二、目录与仓库七层的对应

本批次内部**保留原项目目录名**。原因是校验与聚合脚本按相对路径直接寻址
（`REPO = Path(__file__).parents[2]`，再拼 `01-types/02-units/03-workflow/04-boundary` 常量）；
一旦改名，37 章校验与四个引擎全部失效，等于把成果变成死数据。
因此采用「物理名不动、语义映射到七层」的方式归位：

| 本批目录 | 对应仓库层级 | 装什么 |
|---|---|---|
| `01-types/` | **01-rules** | 四套类型注册表（kds-15 / info-ku-8 / pnp-9 / wf-v4.0-8）、字段总表、体系差异报告、全局基线状态 |
| `sources/` | **02-sources** | 章节目录登记 `chapter-inventory.json`（只登记状态，不含正文） |
| `02-units/` | **03-knowledge** | 知识元候选、语料回读夹具、分类账与缺口池；`batches/` 下是对照用的已发布批次源工程 |
| `03-workflow/` | **06-workflow** | 工作流规则锚定、基线版本、调整信号与提案、逐小节覆盖台账 |
| `04-boundary/` | **07-boundary** | 边界审查、发现状态、图谱候选、类型边界池；`close-reading/` 是全书精读卡与工作单 |
| `04-boundary/reports/` | **04-processing** | 聚合报告、覆盖台账、类型审查、门槛体检、验证 JSON |
| `*/scripts/` | **05-scripts** | 各步机械脚本（adapt_* / validate_* / aggregate / render / build_graph_candidates / audit） |
| `contracts/`、`skills/` | 批次公共 | 四步契约、不编造规则、四个可复用技能说明 |

详见 [LAYER-MAP.md](LAYER-MAP.md)。

## 三、精读成果在哪里

- 逐章精读卡：`04-boundary/close-reading/extracts/ch01.json … ch37.json`（一篇一章，含 units / relations / figures / boundary_notes）
- 逐章阅读工作单：`04-boundary/close-reading/workorders/ch01.json … ch37.json`（按行号切好小节与逐字原文）
- 阅读规范：`04-boundary/close-reading/READING-SPEC.md`
- 覆盖台账：`04-boundary/chapters/CHAPTER-COVERAGE-CLOSE.md`
- 类型边界审查：`04-boundary/reviews/TYPE-BOUNDARY-REVIEW-CLOSE.md`
- 边界疑点池：`04-boundary/pools/BOUNDARY-POOLS-CLOSE.md`
- 发现状态：`04-boundary/discovery/DISCOVERY-STATE-CLOSE.md`
- 37 张章节候选图：`04-boundary/graph/`
- 校验总表：`04-boundary/reports/CLOSE-READ-VALIDATION.json`

## 四、复核方式

在本批次根目录（即本 README 所在目录）执行：

```bash
python -B -X utf8 04-boundary/scripts/validate_close_read.py        # 全书 37 章校验
python -B -X utf8 04-boundary/scripts/aggregate_close_read.py       # 聚合
python -B -X utf8 04-boundary/scripts/render_close_read.py          # 渲染 6 份报告
python -B -X utf8 04-boundary/scripts/build_graph_candidates.py     # 导出 37 张候选图
python -B -X utf8 04-boundary/scripts/audit_structure.py            # 结构体检
```

## 五、边界与未决事项（诚实标注）

1. **图谱仍是候选图**，不是正式 `graph.html`：Topic/Theme/Dimension/Domain 层级归属为 0，
   按手册不能替用户推断归属。
2. **全局生效基线未选定**：`01-types/registry/active-types.json` 的 `active_system_id` 仍为 `null`，
   批次自带 `kds-15`，两者如实并存，未替用户裁决。
3. **源书不在库内**：`02-sources/` 只登记章节清单与指纹，45 份 PDF 与 791 张图的原始文件仍在本地
   `Desktop/世界设计史/`，未随库上传。
4. **`02-units/batches/` 下的 `ArtDeco-KU`、`ADBook-KU` 是源工程**，内容与本库
   `03-knowledge/units/`、`batches/book-2012/` 的已发布版本同源；保留是为了让第二步、第四步脚本可运行。
5. 一个 36 MB 的中间产物 `02-units/book-adaptation/registry/book-unit-adaptation.json`
   已随批入库（GitHub 单文件上限 100 MB 以内），若只关心成果可忽略。
