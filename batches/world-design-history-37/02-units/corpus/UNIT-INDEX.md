# 第二步 · 真实语料回读索引（SELFTEST，非正式卡库）

> 输入是磁盘上真实存在的 `知识元分析/PNP-KU/examples.md`（18 篇完整卡片源稿）。
> 下表每一行都对应原文件的一段真实行区间；**这些不是你设计史知识库里的知识元**，
> 而是用来验证「具体知识元适配引擎」的回归夹具。`not_a_formal_card = true`。

| # | 真实对象（源稿标题） | 源稿 type | 行区间 | 元数据字段 | 内容分组 | 关系记录 | 证据行 | 图观测 | SourceRef |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 弗朗西斯·詹姆斯·赫伯特·哈斯克尔（Francis James Herbert Haskell） | `person` | L35–L558 | 6 | 10 | 26 | 65 | 0 | 500 |
| 2 | 卡拉瓦乔（Caravaggio） | `person` | L572–L986 | 6 | 9 | 67 | 39 | 4 | 552 |
| 3 | 阿尔多布兰迪尼家族（Aldobrandini Family） | `family` | L1003–L1123 | 6 | 10 | 2 | 23 | 0 | 141 |
| 4 | 博尔盖塞家族（Borghese Family） | `family` | L1137–L1248 | 6 | 7 | 3 | 30 | 0 | 123 |
| 5 | 圣路加学院（Accademia di S. Luca） | `institution` | L1265–L1476 | 6 | 7 | 26 | 52 | 0 | 214 |
| 6 | 科雷尔博物馆（Museo Correr） | `institution` | L1490–L1638 | 6 | 8 | 10 | 31 | 23 | 214 |
| 7 | 罗马（Rome） | `place` | L1655–L2354 | 6 | 8 | 37 | 245 | 57 | 840 |
| 8 | 威尼斯（Venice） | `place` | L2368–L2726 | 6 | 10 | 28 | 147 | 39 | 468 |
| 9 | 乔瓦尼·佩萨罗总督纪念碑（Monument to Doge Giovanni Pesaro） | `work` | L2743–L3024 | 6 | 8 | 12 | 44 | 7 | 307 |
| 10 | 圭多·本蒂沃利奥枢机肖像（Portrait of Cardinal Guido Bentivoglio） | `work` | L3038–L3316 | 6 | 9 | 13 | 15 | 3 | 322 |
| 11 | 《赞助人与画家》（Patrons and Painters） | `archive` | L3333–L4672 | 6 | 8 | 387 | 155 | 6 | 1272 |
| 12 | 罗马法国学院主管与王室建筑总监通信集（Correspondence of the Directors of the French Academy in Rome with the Superintendents | `archive` | L4686–L4855 | 6 | 8 | 7 | 22 | 0 | 205 |
| 13 | 祭坛画（Altarpiece） | `term` | L4872–L5060 | 6 | 8 | 0 | 43 | 0 | 203 |
| 14 | 定金（Caparra） | `term` | L5074–L5227 | 6 | 5 | 0 | 43 | 0 | 159 |
| 15 | 委托合同订立惯例（Commission contracting） | `procedure` | L5244–L5541 | 6 | 6 | 0 | 46 | 0 | 313 |
| 16 | 定金、进度款与结算（Advances, instalments and final payment） | `procedure` | L5555–L5693 | 6 | 5 | 0 | 20 | 0 | 149 |
| 17 | 圭尔奇诺西西里祭坛画图像询问（1665）（Guercino's Questions about a Sicilian Altarpiece (1665)） | `event` | L5710–L5805 | 6 | 5 | 3 | 23 | 0 | 105 |
| 18 | 卡迪纳尔安东尼奥在纳沃纳广场组织的中世纪式骑士比武（1634）（Cardinal Antonio’s Medieval Joust in Piazza Navona (1634)） | `event` | L5819–L5907 | 6 | 6 | 0 | 27 | 1 | 85 |

合计 18 张候选卡；全部 `my_agent_decision = pending`（脚本不判准入）。

