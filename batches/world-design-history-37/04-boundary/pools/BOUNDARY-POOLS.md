# 第四步 · 边界缺口池

> 生成：2026-12-07 20:31:41　·　共 34 条，晋升 0 条、删除 0 条。

进池、不删除、可复活；superseded 替代而非抹除；本步 0 晋升。（手册 L52 / L538 / L539 / L555）

| ID | 缺口类 | 名称 | 来源 | 计入门槛 | 状态 |
|---|---|---|---|---|---|
| `BP-001` | predicate | 设计 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-002` | predicate | 共同创办 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-003` | predicate | 任建筑师兼总监 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-004` | predicate | 任总设计师 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-005` | predicate | 创作 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-006` | predicate | 创作（图注署名） | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-007` | predicate | 用作该刊封面 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-008` | predicate | 用作该期封面 | real_batch_ArtDeco-KU | 是 | `in_pool` |
| `BP-009` | predicate | 第二步 selftest 谓词池（18 项，整体不合并） | selftest_corpus_examples.md | 否 | `in_pool` |
| `BP-010` | new_type | 第二步 selftest 类型覆盖差异（6 项） | selftest_corpus_examples.md | 否 | `in_pool` |
| `BP-011` | boundary_pair | 建筑 ↔ 作品 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-012` | boundary_pair | 术语 ↔ 观念 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-013` | boundary_pair | 文化 ↔ 事件 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-014` | boundary_pair | 出版物 ↔ 作品 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-015` | boundary_pair | 地点 ↔ 建筑 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-016` | other_pool | 格雷西克国家大楼的法定遗产认定 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-017` | other_pool | 万隆“全球装饰艺术建筑最多”称号 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-018` | other_pool | Van Drop／Van Dorp | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-019` | other_pool | 林森等肖像人物 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-020` | other_pool | M. Peil（此段） | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-021` | other_pool | Calori 与 Vanden-Eynden（此条） | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-022` | other_pool | 斯胡马克的出生地表述 | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-023` | figure_asset | 未定位图像引用（161 条） | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-024` | field | 中文内容分组 vs 机器字段名（观察项） | real_batch_ArtDeco-KU | 否 | `in_pool` |
| `BP-025` | workflow_proposal | P-01 选定生效基线后锁定类型/字段映射 | step3_B_proposals | 否 | `in_pool` |
| `BP-026` | workflow_proposal | P-02 章节到位后按章→节→小节登记与切分（已完成 discovery 层） | step3_B_proposals | 否 | `in_pool` |
| `BP-027` | workflow_proposal | P-03 类型覆盖差异只入 Other 池，不新增类型 | step3_B_proposals | 否 | `in_pool` |
| `BP-028` | workflow_proposal | P-04 谓词缺口达标项只进入「再评估」，不自动转正 | step3_B_proposals | 否 | `in_pool` |
| `BP-029` | workflow_proposal | P-05 字段缺口 0 项：无需调整 | step3_B_proposals | 否 | `in_pool` |
| `BP-030` | workflow_proposal | P-06 示例图维持「图示证据资产」登记，不新增类型 | step3_B_proposals | 否 | `in_pool` |
| `BP-031` | workflow_proposal | P-07 增量发现保持未触发 | step3_B_proposals | 否 | `in_pool` |
| `BP-032` | workflow_proposal | P-08 规则同步：把第三步已实现的机械流程写入契约（事实同步，非规则变更） | step3_B_proposals | 否 | `in_pool` |
| `BP-033` | workflow_proposal | P-09 真实书 discovery 层纳入 8.2 阅读提炼流程，语义精读仍待 Agent | step3_B_proposals | 否 | `in_pool` |
| `BP-034` | workflow_proposal | P-10 正式建卡 blocker 由『章节未交付』更新为『基线未选 + 语义裁决未做』 | step3_B_proposals | 否 | `in_pool` |

## 按类统计

- `workflow_proposal`：10 条
- `predicate`：9 条
- `other_pool`：7 条
- `boundary_pair`：5 条
- `new_type`：1 条
- `figure_asset`：1 条
- `field`：1 条

## 生命周期字段

每条都带 `lifecycle { state, superseded_by, revived_from, deletable:false }`；后续若出现替代关系，写 `superseded_by` 而不是删除条目。

## 明确未做

- 没有把 selftest 语料与真实批次的计数合并；
- 没有把第三步未授权提案当作已裁决输入；
- 没有为 161 条图像引用新增类型或伪造本地路径；
- 没有替 P4 相邻类型写判定问（值为 null，待 Agent 裁决）。
