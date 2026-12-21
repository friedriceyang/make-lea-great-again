# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-21 晨扫上屏实读验收（Chromium 真浏览器，不靠 HTTP 200）"""
import json, os
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261221", "00")
URL = "http://127.0.0.1:8899/"
EXE = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1259\chrome-win64\chrome.exe"
ledger = json.load(open(os.path.join(ZT, "data", "public_bid_ledger_20261221.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(ZT, "data", "inquiry_collect_20261221.json"), encoding="utf-8"))
match = json.load(open(os.path.join(ZT, "data", "cust_inq_match_20261221.json"), encoding="utf-8"))

res = {"url": URL, "checks": {}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(2500)
    home_text = pg.inner_text("body")
    res["title"] = pg.title()
    res["home_head"] = home_text[:500]

    data = pg.evaluate("() => JSON.parse(document.getElementById('ncD').textContent)")
    cal = data.get("inq_caliber", {})
    feed = data.get("feed", [])
    groups = data.get("inq_match_groups", [])
    res["caliber"] = cal
    res["feed_count"] = len(feed)
    res["groups"] = [{"name": g.get("name"), "state": g.get("state"), "items": len(g.get("items", []))} for g in groups]

    # 与当日台账逐条比对 9 条新在期公告（标题/采购方/截止/来源/未过期）
    ledger_by_key = {x["key"]: x for x in ledger.get("new_verified", [])}
    matched_new = []
    for key, lx in ledger_by_key.items():
        hit = next((x for x in feed if x.get("n") == lx["project_name"] and x.get("b") == lx["buyer"]), None)
        ok = bool(hit and hit.get("dl") is not None and hit.get("dl_raw") == lx["bid_deadline"] and hit.get("src") == "联网核验" and not hit.get("expired"))
        matched_new.append({"key": key, "buyer": lx["buyer"], "ok": ok,
                            "feed_dl": hit.get("dl_raw") if hit else None, "src": hit.get("src") if hit else None})
    res["new_verified_feed_match"] = matched_new

    # 页面内从商机视图（04）实读
    pg.get_by_role("button", name="04商机视图").click()
    pg.wait_for_timeout(2500)
    opp_text = pg.inner_text("body")
    res["opp_text_sample"] = opp_text[:1800]

    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["标题为夜之城数据中台"] = res["title"] == "夜之城数据中台"
    res["checks"]["版本 V3.4-2026-12-21"] = "V3.4-2026-12-21" in home_text
    res["checks"]["SNAPSHOT 2026-12-21"] = "SNAPSHOT 2026-12-21" in home_text
    res["checks"]["编辑布局按钮"] = pg.locator("#btnEdit").count() > 0
    res["checks"]["商机视图公开标讯 215 条（库内 170 + 联网核验 45）"] = ("公开标讯" in opp_text and "215条" in opp_text and "库内 170 + 联网核验 45" in opp_text)
    res["checks"]["已匹配 2条·1户 / M1 0·M2 2"] = ("2条 · 1 户" in opp_text and "M1 0 · M2 2" in opp_text)
    res["checks"]["页面口径 public215/web45/expired16/leads10"] = (
        cal.get("public") == 215 and cal.get("web") == 45 and cal.get("web_expired") == 16 and cal.get("leads") == 10)
    res["checks"]["页面匹配 2条/1户/M2=2/M1=0"] = (
        cal.get("matched_items") == 2 and cal.get("matched_customers") == 1 and cal.get("m2") == 2 and cal.get("m1") == 0)
    res["checks"]["客户分组=北京铭邦(2)"] = (
        len(groups) == 1 and groups[0]["name"] == "北京铭邦科技有限公司" and len(groups[0]["items"]) == 2)
    res["checks"]["9条新在期公告全部上屏且截止/来源一致"] = (len(matched_new) == 9 and all(x["ok"] for x in matched_new))
    res["checks"]["页面可见税务系统与外交部匹配"] = ("税务系统2026年复印纸" in opp_text and "外交部机关及驻外机构服务中心" in opp_text)
    res["checks"]["商机页显示2条·1户且含北京铭邦"] = ("2条 · 1 户" in opp_text and "北京铭邦科技有限公司" in opp_text)
    res["checks"]["已截止黑龙江高法匹配已清理"] = ("黑龙江省高级人民法院" not in opp_text and cal.get("match_pruned_expired") == 0)

    pg.screenshot(path=os.path.join(OUT, "accept_opp.png"), full_page=False)
    pg.get_by_role("button", name="01经营总览").click()
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, "accept_home.png"), full_page=False)
    b.close()

res["counts"] = {
    "new_verified": len(ledger.get("new_verified", [])),
    "new_expired": ledger.get("counts", {}).get("new_expired"),
    "expired_total": ledger.get("counts", {}).get("expired_total"),
    "web_valid": collect.get("caliber", {}).get("web_valid"),
    "web_expired": collect.get("caliber", {}).get("web_expired"),
    "leads": collect.get("caliber", {}).get("leads"),
    "matched_customers": match.get("funnel", {}).get("weak_m2"),
    "matched_items": match.get("funnel", {}).get("web_items"),
}
json.dump(res, open(os.path.join(OUT, "accept_page_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "caliber", "feed_count", "groups", "counts", "checks")}, ensure_ascii=False, indent=2))
if not all(res["checks"].values()):
    print("FAILED", [k for k, v in res["checks"].items() if not v])
    raise SystemExit(2)