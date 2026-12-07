# 生成与校验脚本（说明）

本目录只保留说明。批次的生成脚本在本地知识库的批次目录中运行（路径依赖知识库根与原始 `02-sources`），
未随仓库发布，原因有二：

1. 脚本按批次的临时目录读写（`04-processing/decisions.json` → `03-knowledge/units/`），
   随仓库发布会产生第二套可写路径，容易与仓库内容不同步；
2. 校验脚本部分锚定本地规范文件（`知识蒸馏系统搭建手册`、`pipeline.md`），仓库内没有这两份原文件。

仓库内保留的校验脚本是 [`verify_counts.py`](verify_counts.py)：它只读本批次目录，不依赖知识库根，
可离线核对卡片、证据、索引、关系、图注与内部链接的数量和对应关系。

## 本地流水线（供复现参考）

| 步骤 | 脚本 | 产出 |
|---|---|---|
| 类型适配 | `scan_type_anchors.py` → `build_type_adaptation.py` → `validate_type_adaptation.py` | `01-rules/type-adaptation.json`、`TYPE-ADAPTATION.md` |
| 首批建卡 | `build_units.py` → `validate_units.py` | 29 张种子卡与证据 |
| 第1章逐节精读 | 7 个分节提取 → `build_chapter1.py` | 79 个单元、48 条关系、31 条图注、52 条边界案例 |
| 索引 | `rebuild_index.py` | `03-knowledge/UNIT-INDEX.md` |
| 工作流观察 | `observe_workflow.py` → `validate_workflow.py` | `06-workflow/` |
| 边界审查 | `build_boundary_review.py` | `07-boundary/BOUNDARY-REVIEW.md` |

所有产出都带“文件 + 行号 + 逐字引文”，可由 `verify_counts.py` 复核数量与对应关系。
