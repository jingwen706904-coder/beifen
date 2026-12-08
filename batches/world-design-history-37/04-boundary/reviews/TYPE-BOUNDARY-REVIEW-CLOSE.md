# 类型边界审查（逐小节精读实测）

生成时间：2026-12-08 06:27

注册 15 类，实际用到 **15 类**；未使用：无。

未使用 ≠ 应删除（P8 进池、不删除、可复活）。

| 类型 | type_id | id 来源 | 用量 | pending | 出现章 | 样例 |
|---|---|---|---:|---:|---|---|
| 人物 | `person` | observed_alias_only | 4317 | 66 | 37 | 刘易斯·芒福德；克里斯托弗·斯特林格（Christopher Stringer）；米尔福德·沃尔波夫（Milford Wolpoff）；路易斯·利基（Louis Leakey） |
| 家族 | `family` | observed_alias_only | 17 | 0 | 10 | 林堡家（Limbourgs）；巴努·穆萨兄弟；梅蒂奇家族；梅蒂奇家族 |
| 机构 | `institution` | observed_alias_only | 2408 | 58 | 35 | 装甲工厂；封建庄园；修道院；缮写室（scriptoria） |
| 政治主体 | `None` | not_stated_in_source | 236 | 29 | 29 | 城邦；法老；夏朝；商朝 |
| 文明 | `None` | not_stated_in_source | 22 | 3 | 4 | 苏美尔；奥贝德文明（Ubaid）；埃及文明；基克拉迪文明（Cycladic） |
| 文化 | `None` | not_stated_in_source | 216 | 38 | 31 | 奥杜韦文化（Oldowan）；阿舍利文化（Acheulean）；莫斯特文化（Mousterian，Mode 3）；奥瑞纳文化（Aurignacian，Mode 4） |
| 地点 | `place` | observed_alias_only | 331 | 8 | 36 | 奥杜韦峡谷；美索不达米亚；比布鲁斯（Byblos）；迦太基（Carthage） |
| 建筑 | `None` | not_stated_in_source | 285 | 11 | 33 | 金字塔；帕特农神庙(Parthenon)；哥特式教堂；巴黎圣母院（Notre-Dame de Paris） |
| 作品 | `work` | observed_alias_only | 1897 | 84 | 37 | 传达意义的图片；手斧；身体装饰（项链、手镯、象牙珠）；细石器（Mode 5） |
| 出版物 | `publication` | observed_alias_only | 1258 | 36 | 37 | 《人类进化过程》（The Transformations of Man）；威尔逊 1851 年专著；《死亡之书》（Book of the Dead）；《考工记》 |
| 档案 | `None` | not_stated_in_source | 44 | 4 | 18 | 泥板文书；埃及卷轴；竹简；建筑草稿 |
| 术语 | `term` | observed_alias_only | 535 | 36 | 37 | 能人（Homo habilis）；设计（design）；史前（prehistoric）；史前史（prehistory） |
| 观念 | `None` | not_stated_in_source | 342 | 32 | 34 | 语言源于肢体动作说；「走出非洲」理论；人类多地区独立进化说；手斧象征性用途说 |
| 事件 | `event` | observed_alias_only | 485 | 10 | 34 | 工业革命；书写系统的独立起源；DNA 样本比较研究；从游牧到定居的转变 |
| 工序 | `None` | not_stated_in_source | 144 | 6 | 31 | 工具制造；勒瓦卢瓦技术（Levallois technique）；制陶；上釉 |

## 判定问（逐字取自第一步注册表，不另行编写）

- **人物**：可指认到单个自然人，且来源有实质陈述
- **家族**：成员资格由血缘／婚姻／收养决定
- **机构**：成员资格由章程／职务／加入程序决定，不行使公共权力
- **政治主体**：可立法／征税／司法／外交／行政强制
- **文明**：已进入国家阶段的最大社会文化单位
- **文化**：弥散共享的实践／形态／传统／运动，无固定组织边界
- **地点**：可说「在……之内」
- **建筑**：被建造、不可移动、可进入
- **作品**：被制作、可移动、可观看／触摸
- **出版物**：经刊行、具书目身份
- **档案**：未刊、文献形态
- **术语**：可下定义，指向一个具体词
- **观念**：需一个以上术语才能说清的思想整体
- **事件**：一次性、有起止时间与参与者
- **工序**：可重复、有角色与步骤
