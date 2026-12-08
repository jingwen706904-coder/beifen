# -*- coding: utf-8 -*-
"""Mechanical anchor scan for ADBook-KU step 1 (type adaptation).

This script does NOT decide types and does NOT build knowledge units.
It only reports regex hits of type-specific cues in the real chapter files,
so that the Agent can judge applicability against actual text. Every hit
 carries file + real line number + the verbatim line.
"""
import json, os, re, sys

BATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BATCH, "02-sources")

CUE = {
    "person": [
        r"（[A-Z][A-Za-zÀ-ÿ.\-'’ ]{2,40}[,，]\s*1[5-9]\d{2}\s*[—–\-]\s*(?:1[5-9]\d{2}|\d{4})）",
        r"（[A-Z][A-Za-zÀ-ÿ.\-'’ ]{2,40}\s*1[5-9]\d{2}\s*[—–\-]\s*(?:1[5-9]\d{2}|\d{4})）",
        r"（[^（）]{2,14}[,，]\s*1[5-9]\d{2}\s*[—–\-]\s*(?:1[5-9]\d{2}|\d{4})）",
    ],
    "family": [r"[\u4e00-\u9fa5]{2,6}家族"],
    "institution": [
        r"[\u4e00-\u9fa5A-Za-z·&\-]{2,22}(?:协会|联盟|联合会|委员会|基金会|同盟|学院|学校|大学|博物馆|美术馆|博物院|研究院|研究所|事务所|工坊|公司|出版社|百货公司|集团|工厂|剧院|制造联盟)",
    ],
    "polity": [
        r"[\u4e00-\u9fa5]{2,8}(?:政府|共和国|帝国|王国|纳粹|议会|联邦)",
    ],
    "civilization": [r"[\u4e00-\u9fa5]{2,8}文明"],
    "culture": [
        r"[\u4e00-\u9fa5A-Za-z]{2,14}(?:运动|文艺复兴|风格|爵士乐|思潮)",
    ],
    "place": [
        r"(?:巴黎|纽约|伦敦|上海|柏林|维也纳|慕尼黑|阿姆斯特丹|芝加哥|底特律|洛杉矶|约翰内斯堡|开普敦|巴格达|悉尼|墨尔本|东京|北京|杭州|孟买|卡拉奇|突尼斯|阿尔及尔|布拉格|布鲁塞尔|米兰|都灵|蒙扎|斯德哥尔摩|赫尔辛基|哥本哈根|奥斯陆|马赛|里昂|南锡|波尔多|法兰克福|斯图加特|魏玛|德绍|布达佩斯|华沙|里加|塔林|贝尔格莱德|萨格勒布|伊斯坦布尔|开罗|亚历山大|墨西哥城|布宜诺斯艾利斯|里约热内卢|圣保罗|哈瓦那|新德里|加尔各答|曼谷|新加坡|香港|天津|广州|南京|武汉|重庆|魁北克|蒙特利尔|多伦多|惠灵顿|奥克兰|那不勒斯|佛罗伦萨|威尼斯|罗马|热那亚|巴塞罗那|马德里|里斯本|波尔图|安特卫普|鹿特丹|海牙|乌德勒支|埃森|科隆|汉堡|不莱梅|卡尔斯鲁厄|达姆施塔特)",
    ],
    "building": [
        r"[\u4e00-\u9fa5A-Za-z0-9·\-]{2,24}(?:大厦|大楼|饭店|酒店|公寓|别墅|教堂|校舍|剧院|电影院|市政厅|火车站|展览馆|展馆|住宅|宫殿|陵墓|神庙|摩天楼)",
        r"(?:洛克菲勒中心|克莱斯勒大楼|帝国大厦|萨伏伊别墅|马赛公寓|朗香教堂|落水山庄|包豪斯校舍|华懋饭店|施特兰德皇宫大酒店|玛雅剧院|艾丝康舍大厦|卡尔顿电影院|图新斯基电影院|法古斯工厂|拉金大厦|美国广播中心大厦|麦克格劳－希尔大厦)",
    ],
    "work": [r"《[^》]{1,34}》"],
    "publication": [
        r"《[^》]{1,24}》(?:杂志|期刊|报|月刊|周刊)?",
        r"(?:杂志|期刊|刊物|月刊|周刊|号外)[《「]?[^》，。]{0,20}",
    ],
    "archive": [r"(?:手稿|档案|信札|未刊|手记|日记|函件)"],
    "term": [
        r"“([^”]{2,14})”",
        r"##\s*[^（#]{2,16}（[A-Za-zÀ-ÿ][^）]{2,40}）",
    ],
    "concept": [
        r"[\u4e00-\u9fa5]{2,14}(?:主义|观念|思想|精神|原则|美学观?)",
    ],
    "event": [
        r"\d{4}\s*年[^。；]{0,24}(?:博览会|展览会|展览|开幕|举办|举行|爆发|发现|成立|颁布|闭幕)",
        r"(?:第一次世界大战|第二次世界大战|大萧条|图坦卡蒙墓的发现|巴黎国际博览会|殖民地博览会|帝国展览会)",
    ],
    "procedure": [
        r"[\u4e00-\u9fa5]{2,12}(?:工艺|技法|铸造|髹涂|镶嵌|熔接|电镀|轧凹|雕版|印刷|焊接|锻造|织造|镀金|上漆|彩绘|雕刻|模压|吹制)",
    ],
}


def chapter_title(lines):
    for ln in lines[:40]:
        m = re.match(r"^#\s+(.*)$", ln.strip())
        if m:
            return m.group(1).strip()
    return ""


def main():
    files = sorted(f for f in os.listdir(SRC) if f.endswith(".md"))
    chapters = {}
    data = {t: [] for t in CUE}
    for fn in files:
        path = os.path.join(SRC, fn)
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        chapters[fn] = {"title": chapter_title(lines), "lines": len(lines)}
        for t, pats in CUE.items():
            for pat in pats:
                rx = re.compile(pat)
                for i, ln in enumerate(lines, 1):
                    for m in rx.finditer(ln):
                        data[t].append({
                            "text": m.group(1) if m.groups() else m.group(0),
                            "file": fn,
                            "line": i,
                            "quote": ln.strip()[:300],
                        })
    out = {"chapters": chapters, "types": {}}
    for t, hits in data.items():
        uniq = {}
        for h in hits:
            key = re.sub(r"\s+", "", h["text"])
            if key not in uniq:
                uniq[key] = h
        out["types"][t] = {
            "raw_hits": len(hits),
            "unique_texts": len(uniq),
            "per_chapter": {fn: sum(1 for h in hits if h["file"] == fn) for fn in files},
            "samples": list(uniq.values())[:60],
        }
    with open(os.path.join(BATCH, "04-processing", "type-anchors.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for t, v in out["types"].items():
        print(f"{t:12s} raw={v['raw_hits']:4d} uniq={v['unique_texts']:4d}")


if __name__ == "__main__":
    main()
