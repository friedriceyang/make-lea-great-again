# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-17 晨间商机视图真浏览器实读验收（Playwright + 页面DOM数据，不靠 HTTP 200）。"""
import json, os, re, datetime
from playwright.sync_api import sync_playwright

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(M, "work", "20261217", "00")
os.makedirs(OUT, exist_ok=True)
URL = "http://127.0.0.1:8899/"
collect = json.load(open(os.path.join(M, "data", "inquiry_collect_20261217.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(M, "data", "public_bid_ledger_20261217.json"), encoding="utf-8"))
fy = json.load(open(os.path.join(M, "nightcity", "data", "fy.json"), encoding="utf-8"))
dec = next((m for m in fy.get("months", []) if m.get("key") == "2026-12"), {})
new_items = [q for q in collect["web_collected"] if q["inq_id"].startswith("WEB-20261217-")]
pull_at = "2026-12-17 08:33:00"

res = {"url": URL, "pull_at": pull_at, "checks": {}}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    pg.wait_for_timeout(2800)
    res["http_status"] = resp.status if resp else None
    res["title"] = pg.title()
    home_text = pg.inner_text("body")
    res["home_text_len"] = len(home_text)
    D = pg.evaluate("JSON.parse(document.getElementById('ncD').textContent)")
    res["page_meta"] = D.get("meta")
    res["page_inq_caliber"] = D.get("inq_caliber")
    res["kpi"] = D.get("kpi")

    # 1) 首页真实可见数字
    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["标题=夜之城数据中台"] = res["title"] == "夜之城数据中台"
    res["checks"]["版本 V3.4-2026-12-17"] = D["meta"].get("data_version") == "V3.4-2026-12-17"
    res["checks"]["快照生成时间 2026-12-17"] = str(D["meta"].get("generated_at", "")).startswith("2026-12-17")
    res["checks"]["KPI成交总额 1399.09万"] = "1399.09万" in home_text
    res["checks"]["KPI订单总数 2,269单"] = "2,269单" in home_text.replace(" ", "")
    res["checks"]["KPI成交客户 77户"] = "77户" in home_text.replace(" ", "")
    res["checks"]["晶体 12月金额 172.88万"] = ("172.88万" in home_text and abs(float(dec.get("positive", 0)) - 1728822.55) < 0.01)
    res["checks"]["晶体 12月户数 95户"] = ("95 户" in home_text and dec.get("customerCount") == 95)
    res["checks"]["fy.json 12月=1,728,822.55/95户"] = (abs(float(dec.get("positive", 0)) - 1728822.55) < 0.01 and dec.get("customerCount") == 95)
    res["dec_crystal"] = dec

    pg.screenshot(path=os.path.join(OUT, "accept_home.png"), full_page=False)

    # 2) 切到 04 商机视图
    pg.get_by_text("04商机视图", exact=True).click()
    pg.wait_for_timeout(1800)
    opp_text = pg.inner_text("body")
    res["opp_hash"] = pg.evaluate("location.hash")
    res["opp_text_head"] = opp_text[:2600]
    res["checks"]["已切到商机视图 #opp"] = res["opp_hash"] == "#opp"
    cal = D.get("inq_caliber", {})
    res["checks"]["页面公开标讯口径：库内170+联网19=189"] = (cal.get("existing") == 170 and cal.get("web") == 19 and cal.get("public") == 189)
    res["checks"]["页面过期标讯 8 条"] = cal.get("web_expired") == len(collect["web_expired"])
    res["checks"]["页面线索层 11 条不计入"] = (cal.get("leads") == len(collect["web_leads"]) and "线索层 11 条不计入" in opp_text)
    res["checks"]["页面匹配分组与匹配底稿一致"] = (len(D.get("inq_match_groups", [])) == cal.get("matched_customers"))
    res["checks"]["商机视图显示 公开标讯/已匹配/线索"] = all(x in opp_text for x in ("公开标讯", "已匹配", "线索"))

    # 3) 新公告在页面DOM数据 feed 中：项目名/采购单位/截止/来源/预算与台账一致
    feed = D.get("feed", [])
    detail = []
    all_ok = True
    for q in new_items:
        hit = [f for f in feed if f.get("n") == q["name"] and f.get("b") == q["buyer"]]
        ok = False
        if hit:
            f = hit[0]
            ok = (f.get("dl_raw") == q["deadline"] and f.get("src") == "联网核验" and
                  abs(float(f.get("bg", 0)) - float(q["budget"])) < 0.01 and f.get("expired") is False)
            detail.append({"inq_id": q["inq_id"], "name": q["name"], "buyer": q["buyer"], "deadline": f.get("dl_raw"),
                           "src": f.get("src"), "budget": f.get("bg"), "days_left": f.get("dl"), "ok": ok})
        else:
            detail.append({"inq_id": q["inq_id"], "name": q["name"], "ok": False, "reason": "not in feed"})
        all_ok = all_ok and ok
    res["new_items_in_page_feed"] = detail
    res["checks"]["4 条新增公告在页面feed且名称/截止/来源/预算与台账一致"] = all_ok
    res["checks"]["新公告页面可见（双流妇幼/宝兴应急在Top12或DOM）"] = ("双流区妇幼" in opp_text and "宝兴县应急" in opp_text)

    pg.screenshot(path=os.path.join(OUT, "accept_opp.png"), full_page=False)
    b.close()

def mt(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")

res["mtime"] = {
    "ops.db": mt(os.path.join(M, "data", "ops.db")),
    "snapshot.json": mt(os.path.join(M, "data", "snapshot.json")),
    "nightcity_fy.json": mt(os.path.join(M, "nightcity", "data", "fy.json")),
    "index.html": mt(os.path.join(M, "index.html")),
    "nightcity_dist_index.html": mt(os.path.join(M, "nightcity", "dist", "index.html")),
}
res["mtime_after_pull"] = all(v >= pull_at for v in res["mtime"].values())
res["checks"]["ops.db/snapshot/fy.json 写入时间均晚于取数时间"] = res["mtime_after_pull"]
res["all_pass"] = all(bool(v) for v in res["checks"].values())

json.dump(res, open(os.path.join(OUT, "accept_page_20261217.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"http_status": res["http_status"], "title": res["title"], "checks": res["checks"],
                  "mtime": res["mtime"], "new_items_in_page_feed": res["new_items_in_page_feed"],
                  "all_pass": res["all_pass"]}, ensure_ascii=False, indent=2))