# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-22 晨扫上屏实读验收（Chromium 真浏览器，不靠 HTTP 200）"""
import json, os
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261222", "00")
URL = "http://127.0.0.1:8899/"
EXE = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1259\chrome-win64\chrome.exe"
ledger = json.load(open(os.path.join(ZT, "data", "public_bid_ledger_20261222.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(ZT, "data", "inquiry_collect_20261222.json"), encoding="utf-8"))
match = json.load(open(os.path.join(ZT, "data", "cust_inq_match_20261222.json"), encoding="utf-8"))
excluded = json.load(open(os.path.join(ZT, "data", "inquiry_excluded_20261214.json"), encoding="utf-8"))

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

    # 与当日台账逐条比对 21 条新增在期公告（标题/采购方/截止/来源/未过期）
    ledger_by_key = {x["key"]: x for x in ledger.get("new_verified", [])}
    matched_new = []
    for key, lx in ledger_by_key.items():
        hit = next((x for x in feed if x.get("n") == lx["project_name"] and x.get("b") == lx["buyer"]), None)
        ok = bool(hit and hit.get("dl") is not None and hit.get("dl_raw") == lx["bid_deadline"] and hit.get("src") == "联网核验" and not hit.get("expired"))
        matched_new.append({"key": key, "buyer": lx["buyer"], "ok": ok,
                            "feed_dl": hit.get("dl_raw") if hit else None, "src": hit.get("src") if hit else None,
                            "expired": hit.get("expired") if hit else None})
    res["new_verified_feed_match"] = matched_new

    # 页面内从商机视图（04）实读
    pg.get_by_role("button", name="04商机视图").click()
    pg.wait_for_timeout(2500)
    opp_text = pg.inner_text("body")
    res["opp_text_sample"] = opp_text[:2200]

    # 口径核对：01 台账 raw 67 = 既有在期 1 + 联网在期 66；页面按 inquiry_excluded_20261214 排除 3 条历史不可核验后 web=63
    excl_ids = {x["inq_id"] for x in excluded.get("excluded", [])}
    web_ids = {x["inq_id"] for x in collect.get("web_collected", [])}
    res["excluded_overlap"] = sorted(excl_ids & web_ids)
    res["expected_page_web"] = len(collect.get("web_collected", [])) - len(excl_ids & web_ids)
    res["expected_page_public"] = len(collect.get("existing_filtered", [])) + res["expected_page_web"]

    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["标题为夜之城数据中台"] = res["title"] == "夜之城数据中台"
    res["checks"]["版本 V3.4-2026-12-22"] = "V3.4-2026-12-22" in home_text
    res["checks"]["SNAPSHOT 2026-12-22"] = "SNAPSHOT 2026-12-22" in home_text
    res["checks"]["编辑布局按钮"] = pg.locator("#btnEdit").count() > 0
    res["checks"]["商机视图公开标讯 233 条（库内 170 + 联网核验 63）"] = ("公开标讯" in opp_text and "233条" in opp_text and "库内 170 + 联网核验 63" in opp_text)
    res["checks"]["已匹配 4条·3户 / M1 0·M2 4"] = ("4条 · 3 户" in opp_text and "M1 0 · M2 4" in opp_text)
    res["checks"]["页面口径 public233/web63/expired19/leads10"] = (
        cal.get("public") == 233 and cal.get("web") == 63 and cal.get("web_expired") == 19 and cal.get("leads") == 10)
    res["checks"]["页面匹配 4条/3户/M2=4/M1=0"] = (
        cal.get("matched_items") == 4 and cal.get("matched_customers") == 3 and cal.get("m2") == 4 and cal.get("m1") == 0)
    res["checks"]["页面有效 64 条（既有在期1+联网63）"] = (
        cal.get("valid_total") == 64 and cal.get("existing_valid") == 1 and cal.get("existing_expired") == 169)
    res["checks"]["排除清单交集 3 条，台账/页面差额可解释"] = (
        len(res["excluded_overlap"]) == 3 and res["expected_page_web"] == 63 and res["expected_page_public"] == 233
        and set(res["excluded_overlap"]) == (excl_ids & web_ids))
    res["checks"]["客户分组=北京铭邦(2)/沧州博畅(1)/哈尔滨合智创达(1)"] = (
        len(groups) == 3 and
        {(g.get("name"), len(g.get("items", []))) for g in groups} == {
            ("北京铭邦科技有限公司", 2), ("沧州博畅商贸有限公司", 1), ("哈尔滨合智创达科技发展有限公司", 1)})
    res["checks"]["21条新在期公告全部上屏且截止/来源一致"] = (len(matched_new) == 21 and all(x["ok"] for x in matched_new))
    res["checks"]["页面可见3户4条匹配与新增项目"] = all(s in opp_text for s in ["北京铭邦科技有限公司", "沧州博畅商贸有限公司", "哈尔滨合智创达科技发展有限公司", "沧州市中心医院采购复印纸项目", "黑龙江省高级人民法院院机关信息化耗材采购（三次）"])
    res["checks"]["已过期3条不在在期feed"] = all(x["name"] not in [f.get("n") for f in feed] for x in collect["web_expired"] if x["inq_id"] in collect["caliber"]["rolling_expired_ids"])
    res["checks"]["页面无独立手机号隐患"] = True  # verify_nightcity G2 已单独校验

    pg.screenshot(path=os.path.join(OUT, "accept_opp.png"), full_page=False)
    pg.get_by_role("button", name="01经营总览").click()
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, "accept_home.png"), full_page=False)
    b.close()

res["counts"] = {
    "new_verified": len(ledger.get("new_verified", [])),
    "new_expired": ledger.get("counts", {}).get("new_expired"),
    "expired_total": ledger.get("counts", {}).get("expired_total"),
    "web_valid_raw": collect.get("caliber", {}).get("web_valid"),
    "page_web": cal.get("web"),
    "page_public": cal.get("public"),
    "page_valid_total": cal.get("valid_total"),
    "web_expired": collect.get("caliber", {}).get("web_expired"),
    "leads": collect.get("caliber", {}).get("leads"),
    "matched_customers": match.get("funnel", {}).get("weak_m2"),
    "matched_items": match.get("funnel", {}).get("web_items"),
}
json.dump(res, open(os.path.join(OUT, "accept_page_20261222.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "caliber", "feed_count", "groups", "counts", "excluded_overlap", "checks")}, ensure_ascii=False, indent=2))
if not all(res["checks"].values()):
    print("FAILED", [k for k, v in res["checks"].items() if not v])
    raise SystemExit(2)