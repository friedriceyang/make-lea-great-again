# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-17 上屏实读验收（真浏览器，不靠 HTTP 200）"""
import datetime
import json
import os
import re
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261217", "17")
URL = "http://127.0.0.1:8899/"
PULL_AT = "2026-12-17 17:05:04"
EXPECT = {"amt": 1772651.75, "cnt": 256, "customers": 97,
          "page_amt": "177.27万", "kpi_amt": "1403.47万",
          "kpi_orders": "2,277单", "kpi_cust": "77户"}

res = {"url": URL, "checks": {}}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(3000)
    text = pg.inner_text("body")
    res["text_len"] = len(text)
    res["title"] = pg.title()
    res["sample_nums"] = re.findall(r"\d[\d,]*\.?\d*", text)[:50]

    fy = json.load(open(os.path.join(ZT, "nightcity", "data", "fy.json"), encoding="utf-8"))
    dec = next((m for m in fy.get("months", []) if m.get("key") == "2026-12"), {})
    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["晶体数据层 12月=1,772,651.75 / 97户"] = (
        abs(float(dec.get("positive", 0)) - EXPECT["amt"]) < 0.01
        and dec.get("customerCount") == EXPECT["customers"])
    res["checks"]["晶体当月金额 177.27万"] = EXPECT["page_amt"] in text
    res["checks"]["当月户数 97"] = bool(re.search(r"(^|\D)97(\D|$)", text))
    res["checks"]["版本 V3.4-2026-12-17"] = ("V3.4-2026-12-17" in text)
    res["checks"]["编辑布局按钮"] = bool(pg.locator("#btnEdit").count() > 0)
    res["checks"]["KPI成交总额 1403.47万"] = EXPECT["kpi_amt"] in text
    res["checks"]["KPI订单总数 2,277单"] = EXPECT["kpi_orders"] in text.replace(" ", "")
    res["checks"]["KPI成交客户 77户"] = EXPECT["kpi_cust"] in text.replace(" ", "")
    res["checks"]["数据版本 chip 与快照一致"] = ("SNAPSHOT 2026-12-17 17:10" in text)
    res["displayed"] = {
        "crystal_month_text": re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text).groups()
        if re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text) else None,
        "kpi_header": text[:700],
    }

    pg.screenshot(path=os.path.join(OUT, "accept_home.png"), full_page=False)
    pg.evaluate("location.hash='#ov'")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, "accept_ov.png"), full_page=False)
    pg.evaluate("location.hash='#fy'")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, "accept_fy.png"), full_page=False)
    b.close()


def mt(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")


res["mtime"] = {
    "ops.db": mt(os.path.join(ZT, "data", "ops.db")),
    "snapshot.json": mt(os.path.join(ZT, "data", "snapshot.json")),
    "nightcity_fy.json": mt(os.path.join(ZT, "nightcity", "data", "fy.json")),
    "nightcity_snapshot.json": mt(os.path.join(ZT, "nightcity", "data", "snapshot.json")),
    "index.html": mt(os.path.join(ZT, "index.html")),
    "nightcity_dist_index.html": mt(os.path.join(ZT, "nightcity", "dist", "index.html")),
}
res["pull_at"] = PULL_AT
res["checks"]["三处写入时间均晚于取数"] = all(
    res["mtime"][k] > PULL_AT for k in ("ops.db", "snapshot.json", "nightcity_fy.json"))
json.dump(res, open(os.path.join(OUT, "accept_page_20261217.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "text_len", "checks", "mtime", "pull_at")},
                 ensure_ascii=False, indent=2))
print("\n页面前 700 字：\n", text[:700])
if not all(res["checks"].values()):
    raise SystemExit(2)