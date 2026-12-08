# 正式知识元卡库 · 当前为空

**这个目录刻意保持为空。** 第二步本轮交付的是「具体知识元自动化适配引擎」及其回归验证，
不是《世界设计史》的知识元卡。

## 为什么空

| 阻挡项 | 当前状态 |
|---|---|
| 生效基线 | `01-types/registry/active-types.json` 的 `active_system_id = null`，用户尚未选定 |
| 章节来源 | `sources/chapter-inventory.json` 记录 `file_count: 0`，用户说明第三步才交付设计史章节 |

`02-units/reports/ingest-status.json` 如实记录了这两个 blocker 与 `cards_written: 0`。

## 什么会写进这里

只有同时满足以下条件，`--mode ingest` 才会把卡写进本目录：

1. 用户确认 `active_system_id`（或用 `--system` 显式指定）；
2. 章节文本已交付、在 `sources/` 登记，且文件真实存在；
3. 按章 → 节 → 小节切分后，Agent 完成消歧 / 角色 / 类型 / 准入四问裁决，结论为 `admit`；
4. `validate_units.py` 通过（每条值可回溯、状态诚实、无伪路径）。

在此之前，`corpus/` 里的 18 张卡是**语料回读的回归夹具**（`not_a_formal_card = true`），
来自 `知识元分析/PNP-KU/examples.md`，不是本目录的正式卡，也不代表设计史提取结果。
