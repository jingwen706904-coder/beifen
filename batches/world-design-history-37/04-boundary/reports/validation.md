# 第四步 · 机械校验报告

> 生成：2026-12-07 20:35:34　·　状态 **PASS**

## 复现与重算

- SourceRef：444 条，逐条回磁盘复现 444 条；带 key/value 复核 310 条。
- 规则锚定：42 / 42 条唯一命中。
- 门槛行重算 8 行；缺口池 34 条；相邻类型对 5 组；章节台账 85 行。
- 占位符 / 伪状态扫描：43 个文件。

## 真实计数（从磁盘重算，非产出自述）

| 项 | 值 |
|---|---|
| `catalog_rows` | 63 |
| `catalog_admit` | 56 |
| `catalog_pending` | 4 |
| `catalog_reject` | 3 |
| `relation_candidates` | 11 |
| `figure_rows` | 527 |
| `segments` | 339 |
| `documents` | 20 |
| `units` | 56 |
| `registered_types` | 15 |
| `used_types` | 11 |
| `p4_questions` | ["一次性、有起止时间与参与者", "可下定义，指向一个具体词", "可指认到单个自然人，且来源有实质陈述", "可说「在……之内」", "可重复、有角色与步骤", "弥散共享的实践／形态／传统／运动，无固定组织边界", "成员资格由章程／职务／加入程序决定，不行使公共权力", "经刊行、具书目身份", "被制作、可移动、可观看／触摸", "被建造、不可移动、可进入", "需一个以上术语才能说清的思想整体"] |
| `p4_match` | 56 |
| `p4_admit` | 56 |
| `p4_type_match` | 11 |
| `predicate_groups` | 8 |
| `reassessment` | ["设计"] |
| `step3_proposals` | 10 |
| `step3_applied` | 0 |
| `step3_apply_allowed` | 0 |
| `chapter_pdf_count` | 45 |
| `adbook_toc_lines` | 97 |
| `adbook_toc_entries` | 85 |
| `adbook_stage` | "step-1-type-adaptation" |
| `adbook_no_units` | true |

## 错误

- 无。

## 未校验（留给 Agent 与用户）

- 类型边界的语义判定（P4 单一区分问题由 Agent 裁决）
- 11 条候选关系的端点、方向与是否成立
- 161 条图像引用是否真能对应到原 PDF 的图版
- 56 张卡的类型归属与准入是否正确
- Topic/Theme/Dimension/Domain 的研究问题与共现稳定性
- 用户身份与授权真实性

---

机械 PASS 只说明产出可溯源、计数可重算、状态诚实；不等于语义正确或知识成立。
