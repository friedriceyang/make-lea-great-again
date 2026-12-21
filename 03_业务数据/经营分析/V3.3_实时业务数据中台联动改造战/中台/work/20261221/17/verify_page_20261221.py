# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-21 17点上屏实读验收（真浏览器，不靠 HTTP 200）"""
import datetime
import json
import os
import re
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261221", "17")
URL = "http://127.0.0.1:8899/"
PULL_AT = "2026-12-21 17:03:03"
snap = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
fy = json.load(open(os.path.join(ZT, "nightcity", "data", "fy.json"), encoding="utf-8"))
dec = next((m for m in fy.get("months", []) if m.get("key") == "2026-12"), {})
gen_at = snap["meta"]["generated_at"]
EXPECT = {
    "amt": 2603721.16, "cnt": 307, "customers": 100,
    "page_amt": "260.37万",
    "kpi_amt": "1486.58万",
    "kpi_orders": "2,328单", "kpi_cust": "77户",
    "version": "V3.4-2026-12-21",
    "chip": "SNAPSHOT " + gen_at[:16],
}

res = {"url": URL, "checks": {}, "pull_at": PULL_AT, "expected": EXPECT, "generated_at": gen_at}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(3500)
    text = pg.inner_text("body")
    flat = text.replace(" ", "")
    res["text_len"] = len(text)
    res["title"] = pg.title()
    res["sample_nums"] = re.findall(r"\d[\d,]*\.?\d*", text)[:80]

    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["晶体数据层 12月=2,603,721.16 / 100户"] = (
        abs(float(dec.get("positive", 0)) - EXPECT["amt"]) < 0.01
        and dec.get("customerCount") == EXPECT["customers"])
    res["checks"]["晶体当月金额 260.37万"] = EXPECT["page_amt"] in text
    res["checks"]["当月户数 100"] = bool(re.search(r"(^|\D)100(\D|$)", text))
    res["checks"]["版本 V3.4-2026-12-21"] = EXPECT["version"] in text
    res["checks"]["编辑布局按钮"] = bool(pg.locator("#btnEdit").count() > 0)
    res["checks"]["KPI成交总额 1486.58万"] = EXPECT["kpi_amt"] in text
    res["checks"]["KPI订单总数 2,328单"] = EXPECT["kpi_orders"] in flat
    res["checks"]["KPI成交客户 77户"] = EXPECT["kpi_cust"] in flat
    res["checks"]["数据版本 chip 与快照一致"] = EXPECT["chip"] in text
    res["displayed"] = {
        "crystal_month_text": re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text).groups()
        if re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text) else None,
        "kpi_header": text[:900],
    }

    pg.screenshot(path=os.path.join(OUT, "accept_home_20261221.png"), full_page=False)
    pg.evaluate("location.hash='#ov'")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, "accept_ov_20261221.png"), full_page=False)
    pg.evaluate("location.hash='#fy'")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=os.path.join(OUT, "accept_fy_20261221.png"), full_page=False)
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
res["checks"]["三处写入时间均晚于取数"] = all(
    res["mtime"][k] > PULL_AT for k in ("ops.db", "snapshot.json", "nightcity_fy.json"))
res["checks"]["首页与夜城产物均晚于取数"] = all(
    res["mtime"][k] > PULL_AT for k in ("index.html", "nightcity_dist_index.html"))
json.dump(res, open(os.path.join(OUT, "accept_page_20261221.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "text_len", "checks", "mtime", "pull_at")},
                 ensure_ascii=False, indent=2))
print("\n页面前 900 字：\n", text[:900])
if not all(res["checks"].values()):
    raise SystemExit(2)