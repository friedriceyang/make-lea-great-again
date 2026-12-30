# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-30 17点经营简报上屏实读验收（真浏览器，不靠 HTTP 200）"""
import datetime, json, os
from playwright.sync_api import sync_playwright
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261230", "17")
URL = "http://127.0.0.1:8899/"
PULL_AT = "2026-12-30 17:07:45"
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe"
snap = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
fy = json.load(open(os.path.join(ZT, "nightcity", "data", "fy.json"), encoding="utf-8"))
dec = next(m for m in fy.get("months", []) if m.get("key") == "2026-12")
bt = snap["backend"]["total"]
gen_at = snap["meta"]["generated_at"]
fmt_wan = lambda v: f"{float(v)/10000:.2f}万"
EXPECT = {"dec_amt": float(dec["positive"]), "dec_cnt": 385, "dec_customers": int(dec["customerCount"]),
    "dec_amt_page": fmt_wan(dec["positive"]), "total_amt": float(bt["amt"]), "total_cnt": int(bt["cnt"]),
    "total_cust": int(snap["kpi"]["cust_cnt"]), "total_amt_page": fmt_wan(bt["amt"]),
    "total_cnt_page": f'{int(bt["cnt"]):,}单', "total_cust_page": f'{int(snap["kpi"]["cust_cnt"])}户',
    "version": snap["meta"].get("data_version"), "chip": "SNAPSHOT " + gen_at[:16],
    "fy_positive_page": fmt_wan(fy["positive"]), "fy_net_page": f"{float(fy['net'])/10000:,.2f}万",
    "fy_cust_page": f'{int(fy["customerCount"])}户'}
res = {"url": URL, "checks": {}, "pull_at": PULL_AT, "expected": EXPECT, "generated_at": gen_at}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(4000)
    text = pg.inner_text("body"); flat = text.replace(" ", "")
    res["text_len"] = len(text); res["title"] = pg.title(); c = res["checks"]
    c["HTTP 200"] = res["http_status"] == 200
    c["晶体数据层 12月=3,258,074.11 / 106户"] = abs(EXPECT["dec_amt"] - 3258074.11) < 0.01 and EXPECT["dec_customers"] == 106
    c["晶体当月金额 " + EXPECT["dec_amt_page"]] = EXPECT["dec_amt_page"] in text
    c["当月户数 106户"] = "106 户" in text or "106户" in flat
    c["版本 " + EXPECT["version"]] = EXPECT["version"] in text
    c["编辑布局按钮"] = pg.locator("#btnEdit").count() > 0
    c["KPI成交总额 " + EXPECT["total_amt_page"]] = EXPECT["total_amt_page"] in text
    c["KPI订单总数 " + EXPECT["total_cnt_page"]] = EXPECT["total_cnt_page"] in flat
    c["KPI成交客户 77户"] = EXPECT["total_cust_page"] in flat
    c["FY 正向 " + EXPECT["fy_positive_page"]] = EXPECT["fy_positive_page"] in text
    c["FY 净额 " + EXPECT["fy_net_page"]] = EXPECT["fy_net_page"] in text
    c["FY 客户 138户"] = EXPECT["fy_cust_page"] in flat
    c["数据版本 chip 与快照一致"] = EXPECT["chip"] in text
    res["displayed"] = {"header": text[:500]}
    pg.screenshot(path=os.path.join(OUT, "accept_home_20261230.png"), full_page=False)
    pg.evaluate("location.hash='#ov'"); pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, "accept_ov_20261230.png"), full_page=False)
    pg.evaluate("location.hash='#fy'"); pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, "accept_fy_20261230.png"), full_page=False)
    b.close()
def mt(p): return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")
res["mtime"] = {"ops.db": mt(os.path.join(ZT,"data","ops.db")), "snapshot.json": mt(os.path.join(ZT,"data","snapshot.json")),
    "nightcity_fy.json": mt(os.path.join(ZT,"nightcity","data","fy.json")),
    "nightcity_dist_index.html": mt(os.path.join(ZT,"nightcity","dist","index.html")),
    "index.html": mt(os.path.join(ZT,"index.html")), "report_v34": mt(os.path.join(ZT,"reports","中台V3.4_20261215.html"))}
res["checks"]["三处写入时间均晚于取数"] = all(res["mtime"][k] > PULL_AT for k in ("ops.db","snapshot.json","nightcity_fy.json"))
res["checks"]["首页与夜城产物均晚于取数"] = all(res["mtime"][k] > PULL_AT for k in ("index.html","nightcity_dist_index.html"))
json.dump(res, open(os.path.join(OUT,"accept_page_20261230.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status","title","text_len","checks","mtime","pull_at","expected")}, ensure_ascii=False, indent=2))
print("\n首屏：\n", text[:700])
if not all(res["checks"].values()): raise SystemExit(2)
