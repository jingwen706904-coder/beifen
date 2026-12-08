# 工作流调整信号

| 信号 | 观测 | 工作流含义 |
|---|---|---|
| SIG-01 | 输入为 16 份 MinerU Markdown，来源目录没有 PDF。（markdown_files=16；pdf_files=0） | 按文章清单读取转写文本，并保留原始 PDF 缺失状态。 |
| SIG-02 | 16 份转写中识别到 191 个 H2 标题段，未识别到 H3-H6。（heading_sections=191） | 按文章顺序建立 H2 阅读段任务。 |
| SIG-03 | 首个 H2 标题前有 14 段前置内容，共 384 行。（preamble_units=14；preamble_lines=384） | 将标题前内容也列入精读队列，由阅读者辨认实际内容。 |
| SIG-04 | DH-MD-08 的二级标题含仓储元数据字段，不能都视为正文小节。（source_id=DH-MD-08；metadata_headings=10） | 精读前检查标题用途，记录元数据与正文段落的边界。 |
| SIG-05 | 机器字面池与人工跨体系候选分别留存，语义类型裁决和正式卡均为零。（surface_mentions=1743；cross_system_candidates=83；boundary_cases=18；semantic_type_decisions=0；formal_cards=0） | 分开记录机器召回、人工筛选、类型裁决与正式建卡状态。 |
| SIG-06 | 335 行关系线索未判端点；40 条图片引用没有本地文件，邻近行图注探测识别到 2 条。（relation_lines=335；figure_observations=40；caption_hits=2；missing_images=40） | 关系和图像均保留为线索，人工复核后再登记结果。 |
| SIG-07 | 类型基线尚未选择，正式卡的类型/角色/准入裁决不能启动。（formal_cards=0） | 准备逐篇精读队列；正式卡等待类型基线选择与语义裁决。 |
