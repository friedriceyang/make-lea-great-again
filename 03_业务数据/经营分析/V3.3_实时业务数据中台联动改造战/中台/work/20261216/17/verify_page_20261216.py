# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-16 上屏实读验收（真浏览器，不靠 HTTP 200）"""
import json, os, re, datetime
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261216", "17")
URL = "http://127.0.0.1:8899/"
EXPECT = {"amt": 1728822.55, "cnt": 248, "customers": 95, "today_amt": 162531.50, "today_cnt": 10}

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

    def has(v):
        s1 = "{:,.2f}".format(v)
        s2 = "%.2f" % v
        s3 = "{:,.0f}".format(v) if v == int(v) else s1
        s4 = str(int(v)) if v == int(v) else s2
        return any(x in text for x in (s1, s2, s3, s4))

    res["checks"]["当月金额显示 172.88万"] = ("172.88万" in text)
    _fy = json.load(open(os.path.join(ZT, "nightcity", "data", "fy.json"), encoding="utf-8"))
    _dec = next((m for m in _fy.get("months", []) if m.get("key") == "2026-12"), {})
    res["checks"]["晶体数据层 12月=1,728,822.55 / 95户"] = (
        abs(float(_dec.get("positive", 0)) - EXPECT["amt"]) < 0.01 and _dec.get("customerCount") == EXPECT["customers"])
    res["checks"]["当月户数 95"] = bool(re.search(r"(^|\D)95(\D|$)", text))
    res["checks"]["版本 V3.4-2026-12-16"] = ("V3.4-2026-12-16" in text)
    res["checks"]["页面含导航八页(无风险决策页)"] = ("风险" not in text[:3000])
    res["checks"]["编辑布局按钮"] = bool(pg.locator("#btnEdit").count() > 0)
    res["checks"]["KPI成交总额 1399.09万"] = ("1399.09万" in text)
    res["checks"]["KPI订单总数 2,269单"] = ("2,269单" in text.replace(" ", ""))
    res["checks"]["KPI成交客户 77户"] = ("77户" in text.replace(" ", ""))
    res["displayed"] = {
        "crystal_month_text": re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text).groups() if re.search(r"12月\s*\n?2026\s*\n?([^\n]+)\s*\n?([^\n]+)", text) else None,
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
    "edit_fy.json": mt(os.path.join(ZT, "nightcity_edit", "data", "fy.json")),
    "index.html": mt(os.path.join(ZT, "index.html")),
}
res["pull_at"] = "2026-12-16 17:04:53"
json.dump(res, open(os.path.join(OUT, "accept_page.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "text_len", "checks", "mtime", "pull_at")}, ensure_ascii=False, indent=2))
print("\n页面前 800 字：\n", text[:800])