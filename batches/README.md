# 批次

本仓库按**来源批次**归档。Art Deco 研究文献和书批次共用 KDS-15 类型规则，设计史文献已有来源登记和第一步类型适配。

| 批次 | 来源 | 规模 | 入口 |
|---|---|---|---|
| `art-deco`（仓库根目录） | 20 篇 Art Deco 研究文献 | 56 张卡 / 111 条陈述 / 19 张示例图 | [README](../README.md) |
| [`book-2012`](book-2012/) | 高兵强等著《装饰艺术运动》（上海辞书出版社，2012） | 105 张卡 / 105 份证据表 / 48 条关系 / 31 条图注 / 52 条边界案例 | [批次说明](book-2012/README.md) |
| `design-history-16` | 16 份设计史文献 | 来源登记与第一步类型适配 | [适配报告](../04-processing/reports/design-history-16/step-1-type-adaptation/README.md) |

## Art Deco 的两个批次

- 根目录下的 20 篇文献批次有自己的来源登记、论文记录与核对脚本（`05-scripts/verify_repository.py`），
  其 `03-knowledge/units` 与 `_index.json`、`04-processing/catalog/decisions.json` 一一对应；
  把新来源直接混入会让原有核对失去对象。
- 书批次有 10 份转写文档、105 张卡与 105 份证据表，沿用 01-rules 至 05-scripts 的层级，
  加 06-workflow、07-boundary 两步产出独立成批。
- 两批共用 `kds-15` 类型规则；书批次另存自己的类型适配表（11 类适用），不修改根批次的配置。

## 同一对象对照

| 对象 | 研究文献知识卡 | 书批次知识卡 |
|---|---|---|
| 装饰艺术运动 | [研究文献](../03-knowledge/units/cultures/art-deco-movement.md) | [《装饰艺术运动》](book-2012/03-knowledge/units/cultures/art-deco-movement.md) |
| 1925 年巴黎国际博览会 | [研究文献](../03-knowledge/units/events/paris-1925.md) | [《装饰艺术运动》](book-2012/03-knowledge/units/events/paris-1925.md) |

各卡的陈述和引文沿用对应来源的证据表。[按类型浏览两批卡片](../03-knowledge/README.md)

## 核对

- [论文批次脚本](../05-scripts/verify_repository.py) · [书批次脚本](book-2012/05-scripts/verify_counts.py) · [书批次文件清单](book-2012/04-processing/manifest.json)
- 书批次共 772 个文件。清单记录其中 771 个文件的字节数和 SHA-256，清单自身单独计数。
- [第 1 章关系表](book-2012/04-processing/relations-ch1.json)保留原始的关系端点写法，其中 9 个端点用文字描述。表内的 `brandt-five-panel-screen`、`false-space-and-anti-space`、`oxyacetylene-electroplating` 分别对应[勃兰特装饰屏](book-2012/03-knowledge/units/works/brandt-screen.md)、[假空间／反空间](book-2012/03-knowledge/units/terms/false-space.md)、[氧乙炔熔接与电镀](book-2012/03-knowledge/units/procedures/oxyacetylene-plating.md)三张卡。
