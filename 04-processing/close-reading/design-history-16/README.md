# 设计史文献16篇逐篇精读与边界审查

本目录保存第四步的逐篇人工语义阅读记录。输入批次有16份MinerU Markdown、4,971行；没有原始PDF，且Markdown引用的图像文件均未随输入文件夹提供。[原文转写](../../../02-sources/design-history-16/README.md)已登记于来源层。逐篇报告按原文小节记录摘要、候选知识元、知识主张、关系主张、图注/图示证据和边界问题。

## 逐篇报告

| 来源 | 文献 | 报告 |
|---|---|---|
| DH-MD-01 | 现代设计在中国的早期探索——以刘既漂为线索 | [打开](articles/DH-MD-01.md) |
| DH-MD-02 | 设计学研究议题动向分析——以《设计问题》的文献计量学研究为例 | [打开](articles/DH-MD-02.md) |
| DH-MD-03 | 宋元玻璃世俗化转向与工艺自觉的生成 | [打开](articles/DH-MD-03.md) |
| DH-MD-04 | 20世纪30年代颜水龙台湾工艺调查研究 | [打开](articles/DH-MD-04.md) |
| DH-MD-05 | 自然·制度·文化交互视角下的唐宋女性服饰审美转型逻辑 | [打开](articles/DH-MD-05.md) |
| DH-MD-06 | 日本藏近代中国传统工艺文献整理与价值探析 | [打开](articles/DH-MD-06.md) |
| DH-MD-07 | On the Need for Mapping Design Inequalities | [打开](articles/DH-MD-07.md) |
| DH-MD-08 | Incremental and Radical Innovation: Design Research vs. Technology and Meaning Change | [打开](articles/DH-MD-08.md) |
| DH-MD-09 | Design with the Past through Organizational Exaptation in Rural Hong Kong | [打开](articles/DH-MD-09.md) |
| DH-MD-10 | Graphic Design as a University Discipline in Argentina, 1958–1985 | [打开](articles/DH-MD-10.md) |
| DH-MD-11 | Inspiration and fixation: Questions, methods, findings, and challenges | [打开](articles/DH-MD-11.md) |
| DH-MD-12 | Enhancing novelty with knowledge-based support for Biologically-Inspired Design | [打开](articles/DH-MD-12.md) |
| DH-MD-13 | Devious Design: Digital Infrastructure Challenges for Experimental Ethnography | [打开](articles/DH-MD-13.md) |
| DH-MD-14 | “A dialogue between the real-world and the operational model”: the realities of design in Bruce Archer’s 1968 doctoral thesis | [打开](articles/DH-MD-14.md) |
| DH-MD-15 | 当前题名未识别；文件可确认作者为Cameron Tonkinwise | [打开](articles/DH-MD-15.md) |
| DH-MD-16 | Is Design Finished? Dematerialisation and Changing Things | [打开](articles/DH-MD-16.md) |

## 可复核清单

- [逐篇逐段队列](../../workflow/design-history-16/chapters/READING-QUEUE.md)：205个原文阅读单元的状态。
- [逐段状态记录](catalogs/section-review-ledger.jsonl)：原行范围与当前阅读/图示状态。
- [知识元实体候选](catalogs/knowledge-unit-candidates.jsonl)：跨体系未定型候选；没有正式知识元卡。
- [知识主张候选](catalogs/knowledge-claims.jsonl)：99项有原文定位的作者主张、研究发现或方法定义；不等同事实核验通过。
- [关系主张](catalogs/relation-claims.jsonl)：105条含原文行号的候选关系；没有写入正式关系图。
- [图像/图注证据](catalogs/figure-evidence.jsonl)：48个Markdown或HTML图片引用、36条可见图注候选；其中标题式图注（如DH-MD-08 Figure 3）由逐篇报告另行登记。所有图像资源缺失，图注与图的关系仅登记为邻近候选。
- [图号指引](catalogs/figure-callouts.jsonl)：84行正文“图/Figure”提及及其原文位置。
- [扩展边界发现](reports/BOUNDARY-FINDINGS.md)：在原B01–B18基础上的新增边界审查。
- [数量、行号与来源核对](reports/validation.json)：每份输入SHA256和行数通过；205段覆盖4,971行；报告中的原文行号在来源范围内。

## 当前审查状态

逐篇正文已读并记录；参考文献区仅确认其为书目，不从书目项抽取正文知识主张。所有图片路径在当前输入中缺失，图注与附近图片的配对仅作为邻近候选，不能视作视觉核验。DH-MD-15的当前文章题名未出现在文件中，保持未识别。

全局类型基线仍未选择，正式知识元卡0、正式关系边0。实体候选和知识主张均保留待审，不把任何一种候选映射定为全局正式类型。

在仓库根目录运行 `python 05-scripts/build_design_history_close_reading_audit.py` 可重建本目录的JSONL索引、阅读队列状态与核验报告；它优先读取仓库的原文转写，未找到时才读取桌面“设计史论文献”，不会生成正式知识卡。
