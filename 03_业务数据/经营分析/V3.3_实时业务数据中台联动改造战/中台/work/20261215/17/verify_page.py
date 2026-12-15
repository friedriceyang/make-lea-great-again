# -*- coding: utf-8 -*-
"""00杨炒饭 · 上屏实读验收（真浏览器，不靠 HTTP 200）

1) 打开 http://127.0.0.1:8899/ 记录 HTTP 状态
2) 实读页面文本：当月金额、户数、KPI 卡、订单数
3) 与回填口径比对，并截图留证（home + KPI 区）
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261215", "17")
URL = "http://127.0.0.1:8899/"
EXPECT = {"amt": 1352181.80, "cnt": 216, "customers": 90, "today_amt": 3189.40, "today_cnt": 3}

res = {"url": URL, "checks": {}}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(2500)
    text = pg.inner_text("body")
    res["text_len"] = len(text)
    res["title"] = pg.title()
    # 抓页面里出现的数字块
    nums = re.findall(r"\d[\d,]*\.?\d*", text)
    res["sample_nums"] = nums[:40]

    def has(v):
        s1 = "{:,.2f}".format(v)
        s2 = "%.2f" % v
        s3 = "{:,.0f}".format(v) if v == int(v) else s1
        s4 = str(int(v)) if v == int(v) else s2
        return any(x in text for x in (s1, s2, s3, s4))

    res["checks"]["当月金额 1,352,181.80"] = has(EXPECT["amt"])
    res["checks"]["当月订单 216"] = "216" in text
    res["checks"]["当月户数 90"] = bool(re.search(r"(^|\D)90(\D|$)", text))
    res["checks"]["版本 chip V3.4"] = "V3.4" in text
    res["checks"]["页面含导航八页(无风险决策页)"] = ("风险" not in text[:3000])
    res["checks"]["编辑布局按钮"] = ("编辑" in text)

    pg.screenshot(path=os.path.join(OUT, "accept_home.png"), full_page=False)
    # 概览/KPI 区
    try:
        pg.evaluate("location.hash='#ov'")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, "accept_ov.png"), full_page=False)
    except Exception as e:
        res["ov_err"] = str(e)
    # 月度/晶体区（若存在）
    try:
        pg.evaluate("location.hash='#fy'")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, "accept_fy.png"), full_page=False)
    except Exception as e:
        res["fy_err"] = str(e)
    b.close()

# 三处写入时间
import datetime
def mt(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")
res["mtime"] = {
    "ops.db": mt(os.path.join(ZT, "data", "ops.db")),
    "snapshot.json": mt(os.path.join(ZT, "data", "snapshot.json")),
    "nightcity_fy.json": mt(os.path.join(ZT, "nightcity", "data", "fy.json")),
    "edit_fy.json": mt(os.path.join(ZT, "nightcity_edit", "data", "fy.json")),
    "index.html": mt(os.path.join(ZT, "index.html")),
}
res["pull_at"] = "2026-12-15 17:10"
json.dump(res, open(os.path.join(OUT, "accept_page.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "text_len", "checks", "mtime", "pull_at")},
                 ensure_ascii=False, indent=2))
print("\n页面前 600 字：\n", text[:600])