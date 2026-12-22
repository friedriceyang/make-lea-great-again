# -*- coding: utf-8 -*-
"""抓取中国政府采购网地方公告列表（近几日），按办公纸品/耗材/设备/物资/框架关键词筛选。"""
import re, json, os, urllib.request, concurrent.futures
from html import unescape

OUT = os.path.dirname(os.path.abspath(__file__))
CATS = ["gkzb", "xjgg", "jzxtpgg", "jzxcs", "dylygg"]
BASE = "http://www.ccgp.gov.cn/cggg/dfgg/{cat}/index{page}.htm"
KEY = re.compile(r"复印纸|打印|耗材|办公|文具|硒鼓|墨盒|墨粉|色带|档案|劳保|防护|工作服|床垫|被装|营具|家具|货架|文件柜|碎纸|显示屏|麦克风|计算机|电脑|一体机|扫描仪|投影|框架协议|集采|集中采购|定点|电子卖场|纸")
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def fetch(url):
    req = urllib.request.Request(url, headers=HEAD)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", errors="ignore")

def parse_page(cat, page):
    suffix = "" if page == 0 else "_%d" % page
    url = BASE.format(cat=cat, page=suffix)
    try:
        h = fetch(url)
    except Exception as e:
        return cat, page, [], str(e)
    items = []
    for m in re.finditer(r'<li>\s*<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>.*?</a>\s*发布时间：<em>([^<]+)</em>\s*地域：<em>([^<]*)</em>\s*采购人：<em>([^<]*)</em>', h, re.S):
        href, title, ts, region, buyer = [unescape(x).strip() for x in m.groups()]
        if href.startswith("./"):
            href = "http://www.ccgp.gov.cn/cggg/dfgg/%s/%s" % (cat, href[2:])
        items.append({"cat": cat, "title": title, "time": ts, "region": region, "buyer": buyer, "url": href})
    return cat, page, items, None

def main():
    jobs = [(c, p) for c in CATS for p in range(0, 16)]
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(parse_page, c, p) for c, p in jobs]
        for f in concurrent.futures.as_completed(futs):
            cat, page, items, err = f.result()
            if err:
                print("ERR", cat, page, err)
            results.extend(items)
    # dedupe
    seen, uniq = set(), []
    for x in results:
        if x["url"] in seen:
            continue
        seen.add(x["url"])
        uniq.append(x)
    # filter recent
    recent = [x for x in uniq if x["time"] >= "2026-12-15"]
    hits = [x for x in recent if KEY.search(x["title"]) or KEY.search(x["buyer"])]
    hits.sort(key=lambda x: x["time"], reverse=True)
    json.dump({"all_recent": recent, "hits": hits}, open(os.path.join(OUT, "ccgp_recent_hits_20261222.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fetched unique", len(uniq), "recent>=12-17", len(recent), "hits", len(hits))
    for x in hits:
        print(x["time"], "|", x["cat"], "|", x["region"], "|", x["buyer"], "|", x["title"], "|", x["url"])
    dates = sorted(set(x["time"][:10] for x in uniq))
    print("date range", dates[:3], dates[-5:])

if __name__ == "__main__":
    main()
