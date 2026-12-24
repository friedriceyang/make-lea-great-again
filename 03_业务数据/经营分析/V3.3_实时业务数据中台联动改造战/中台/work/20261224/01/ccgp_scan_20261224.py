# -*- coding: utf-8 -*-
"""2026-12-24 全国盘 CCGP 地方+中央公告扫描（发现层）。"""
import re, json, os, urllib.request, concurrent.futures
from html import unescape

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261224\01"
os.makedirs(ROOT, exist_ok=True)
CATS = ["gkzb", "xjgg", "jzxtpgg", "jzxcs", "dylygg"]
KEY = re.compile(r"复印纸|打印|耗材|办公|文具|硒鼓|墨盒|墨粉|色带|档案|劳保|防护|工作服|床垫|被装|营具|家具|货架|文件柜|碎纸|显示屏|麦克风|计算机|电脑|一体机|扫描仪|投影|框架协议|集采|集中采购|定点|电子卖场|纸")
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
PAGES = 18
WINDOW_START = "2026-12-17"


def fetch(url):
    req = urllib.request.Request(url, headers=HEAD)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", errors="ignore")


def parse_local(cat, page):
    suffix = "" if page == 0 else "_%d" % page
    url = "http://www.ccgp.gov.cn/cggg/dfgg/{cat}/index{page}.htm".format(cat=cat, page=suffix)
    try:
        h = fetch(url)
    except Exception as e:
        return "local", cat, page, [], str(e)
    items = []
    pat = r'<li>\s*<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>.*?</a>\s*发布时间：<em>([^<]+)</em>\s*地域：<em>([^<]*)</em>\s*采购人：<em>([^<]*)</em>'
    for m in re.finditer(pat, h, re.S):
        href, title, ts, region, buyer = [unescape(x).strip() for x in m.groups()]
        if href.startswith("./"):
            href = "http://www.ccgp.gov.cn/cggg/dfgg/%s/%s" % (cat, href[2:])
        items.append({"scope": "local", "cat": cat, "title": title, "time": ts, "region": region, "buyer": buyer, "url": href})
    return "local", cat, page, items, None


def parse_central(cat, page):
    suffix = "" if page == 0 else "_%d" % page
    url = "http://www.ccgp.gov.cn/cggg/zygg/{cat}/index{page}.htm".format(cat=cat, page=suffix)
    try:
        h = fetch(url)
    except Exception as e:
        return "central", cat, page, [], str(e)
    items = []
    pat = r'<li>\s*<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>.*?</a>\s*发布时间：<em>([^<]+)</em>'
    for m in re.finditer(pat, h, re.S):
        href, title, ts = [unescape(x).strip() for x in m.groups()]
        if href.startswith("./"):
            href = "http://www.ccgp.gov.cn/cggg/zygg/%s/%s" % (cat, href[2:])
        items.append({"scope": "central", "cat": cat, "title": title, "time": ts, "region": "中央", "buyer": "", "url": href})
    return "central", cat, page, items, None


def main():
    jobs = [("local", c, p) for c in CATS for p in range(PAGES)] + [("central", c, p) for c in CATS for p in range(PAGES)]
    res, errs = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(parse_local if scope == "local" else parse_central, c, p): (scope, c, p) for scope, c, p in jobs}
        for f in concurrent.futures.as_completed(futs):
            scope, c, p = futs[f]
            try:
                _, cat, page, items, err = f.result()
            except Exception as e:
                errs.append({"scope": scope, "cat": c, "page": p, "error": str(e)})
                continue
            if err:
                errs.append({"scope": scope, "cat": c, "page": p, "error": err})
            else:
                res.extend(items)
    # dedupe by URL
    seen, uniq = set(), []
    for x in res:
        if x["url"] in seen:
            continue
        seen.add(x["url"])
        uniq.append(x)
    recent = [x for x in uniq if x["time"] >= WINDOW_START]
    hits = [x for x in recent if KEY.search(x["title"]) or KEY.search(x.get("buyer", ""))]
    hits.sort(key=lambda x: x["time"], reverse=True)
    out = {"generated_at": "2026-12-24 08:36:00", "window_start": WINDOW_START, "pages_per_cat": PAGES,
           "fetched_unique": len(uniq), "recent": recent, "hits": hits, "errors": errs}
    for scope in ("local", "central"):
        json.dump({"meta": {k: v for k, v in out.items() if k not in ("recent", "hits", "errors")},
                   "hits": [x for x in hits if x["scope"] == scope],
                   "all_recent": [x for x in recent if x["scope"] == scope]},
                  open(os.path.join(ROOT, "%s_recent_hits_20261224.json" % scope), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fetched_unique", len(uniq), "recent", len(recent), "hits", len(hits), "errors", len(errs))
    for x in hits:
        if x["time"] >= "2026-12-23 00:00":
            print(x["time"], "|", x["scope"], "|", x["cat"], "|", x["region"], "|", (x.get("buyer") or "")[:30], "|", x["title"][:150], "|", x["url"])
    dates = sorted(set(x["time"][:10] for x in uniq))
    print("date range", dates[:3], dates[-5:])


if __name__ == "__main__":
    main()

