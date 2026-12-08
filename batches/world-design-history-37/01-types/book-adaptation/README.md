# 第一步（重做）· 基于真实《世界设计史》适配知识元类型与字段

> 用户交付真实书后重做的第一步。只做**类型与字段适配**，不建卡、不判关系、不选基线。

## 真实来源

- 书根：`C:/Users/TJW/Desktop/世界设计史`（不在知识库目录内，此前扫错路径导致误记 0 个 PDF）。
- 45 个章节 PDF + 45 个 `full.md` 解析文本 + 45 份分析报告 + 791 张图片。
- 类型与字段规范：《知识蒸馏系统搭建手册(1).md》，运行时按 needle 逐字解析。

## 产出

| 文件 | 内容 |
|---|---|
| `source-manifest.json` | 45 章逐章路径、字节、sha256、行数；PDF / 报告 / 图片清点 |
| `registry/book-type-adaptation.json` | 15 类逐字定义 + 真实章节字面候选锚点 + 字段适配 |
| `registry/BOOK-TYPE-FIELD-TABLE.md` | 人可读类型-字段-候选总表 |
| `reports/adaptation-log.md` | 适配日志 |
| `reports/validation.json` / `.md` | 机械校验报告 |

## 运行

```bash
cd "C:/Users/TJW/Desktop/知识库/my-agent/01-types/book-adaptation/scripts"
python -X utf8 adapt_book_types.py
python -X utf8 validate_book_types.py
```

## 结果（本次）

- 手册 15 类全部逐字解析；15 类均有真实章节字面候选。
- 元数据 14 项、内容五节 5 节、字段规则 4 条、类型专有字段 5 类、值形式 5 条，全部带手册行号与逐字引文。
- `02-content-fields.md` 磁盘上不存在，10 类详细字段登记缺口，不补写。
- 1034 个小节标题、649 条图注，全部逐字带行号；141 条图注未找到本地图片，如实标记。
- 校验 **PASS：2774/2774 条 SourceRef 逐字复现，0 错误**。

## 诚实边界

- 字面命中只是候选锚点，`admitted = false`、`semantic_decision = pending_agent_review`；不等于已判为该类型。
- 第一步不建卡、不登关系、不生成图谱、`active_system_id` 仍为 `null`。
- 机械 PASS 不保证类型判定正确；语义裁决由 Agent 与用户完成。
